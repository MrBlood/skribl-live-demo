# The Skribl social site: how it is laid out

**Status: agreed, Nov 10. The owner said "all yes" to every default in
section 8.** Nothing here is built yet except where it says "have", and phase
1's first piece, the frame, which section 9 describes.

**Where its pages are, since Dec 21: at the top of the address** (the owner:
"One house at blooby.app with bloobtoob forwarding in for now."), blooby.app/
and not blooby.app/social/, and every address in this file is said so,
whenever its section was written. Section 146 has the move, what stayed in
/social/ and how an old address lands.

**The map since Nov 13 is section 16**: a post is the one thing people
share. Where an earlier section says otherwise (Home holding every drawing,
what Explore and a profile show, no follower counts), section 16 is the
decision. **Its part two, since Nov 14, is section 17**: what any social site
has (bookmarks, reposts and quote posts, mentions, finding people, open
sign-up, push notifications, direct messages), in the owner's order, and one
drawing, one conversation. **Since Nov 17, section 18**: the comment
thread (bubbles, the post's choices on every comment, every list one level
of direct replies, each opening its own page), the owner's yes; step 1
built.

The owner, Nov 10: "we are beginning to build the social media site, so we
need to take care to keep it straight. This may be the beginning of a social
media site that will have millions of users, so keep scale in mind and be
cognizant of all the functions of a social media site... Let's lay this out
well so we don't have to later fix stuff... I hope we can just drop the
pad/flip into skribls.net, but we may have to go it alone and create the
entire site... Let's do this right."

FUTURE.md §3 said to back into a network rather than aim at it, and 6ah said
Skribl must always be able to be its own site. This is the moment of aiming,
on purpose, without giving up the other door.

---

## 1. The one rule that keeps it straight: three layers

| Layer | What it owns | Where it lives |
|---|---|---|
| **Skribl** | Everything about a drawing: Pad, Flip, the players, a skribl's own page, the Gallery and its card, drafts, reports and takedowns of drawings, media storage, the posting API. People are an opaque id it is handed. | the `skribl` package (have) |
| **The site** | Everything about people: accounts, sign-in, profiles, follows, feeds, comments, likes, notifications, settings, moderation of people and words, legal pages, admin. | a new app, `social/`, beside Skribl (working name) |
| **Hosts** | A site that mounts Skribl. skribls.net would be one; our own site is another; `examples/host_app` stays the small worked example (and the stand-in at /host). | wherever each lives |

**The site is a host of Skribl, through the same public seams any host uses**
(`init_skribl`, `create_post`, the author and source resolvers, the
`skribl_inline` macros, the listing API: docs/INTEGRATION.md). It reaches
nothing else inside Skribl, and Skribl never imports the site. A check will
hold both directions, the way `verify_deletion_foundation` holds Skribl to its
own database seam.

Why this shape:

- **If skribls.net says yes,** Pad, Flip and the Gallery drop in exactly as
  they do today, and the site's people-features that skribls.net already has
  simply are not used. **If it says no,** our site is the host. Either way,
  nothing gets ripped out.
- **Anything our site needs from Skribl, every host gets.** The Gallery card
  as a piece a page can embed (the owner's B) is the first example: built for
  our site, usable by skribls.net the same day.
- **Not grown inside `examples/host_app`.** That is a teaching example a few
  hundred lines long; it shows skribls.net how to mount Skribl. Growing the
  real site inside it would bury the lesson and tie the two together.

---

## 2. What a social site has, and what Skribl has already

Phase numbers are section 5's.

| Area | The pieces | Have today | Phase |
|---|---|---|---|
| Accounts | sign up, sign in and out, passkeys, a link by email for a new device, handles, email check, sessions and devices, delete my account, download my data, minimum age | none of its own: identity comes from the host (the demo's stands in) | 1 |
| Profiles | a page per person, a drawn avatar (that draws itself), a few lines about them, links, their skribls, a pinned one | a person's skribls through the listing | 1 |
| Posts | words plus a skribl (or several), edit, delete, who can see it (everyone, followers, link only, just me) | skribls with three visibilities, revocable deletion, account drafts | 1 |
| People | follow, followers, block, mute; later, private accounts that approve followers | none | 2 |
| Feeds | Following (newest first), Explore (the Gallery's New and Hot), a profile's own; later "For you" | Gallery New, Hot, search | 2 |
| Talking | comments and replies, reply with a skribl (FUTURE §4 idea 7), mentions, likes, repost | plays are counted | 2-3 |
| Notifications | an in-app list with an unread count, push to the Home Screen app, email digests, a switch per kind | none | 2-3 |
| Finding things | search people, skribls and tags; hashtags; what is popular | search of titles and captions | 3 |
| Safety | report anything, a moderation queue and tools, block and mute, limits per account, spam signals, takedowns, appeals, suspending an account | reports and takedowns of skribls, limits per address | 1 (basics), then every phase |
| The law | terms, privacy policy, community guidelines, a DMCA agent, the duty to report child abuse imagery (US law), age rules, data export and deletion | Skribl's deletion is real and tested | 1, before public sign-ups |
| Creators | plays, then editions, rights and prints as an artists' co-op (FUTURE 6ag) | plays | 4 |
| Messages | private messages between people | none | later, on purpose |
| Admin | look up a person or post, act on reports, a record of every action taken | Skribl's takedown tools | 1 (small) |
| Apps | Home Screen app, then native apps, both on one versioned API | the Home Screen app | later |
| Other networks | Bluesky and Mastodon can see and follow Skribl people | share cards already unfurl there | later |

**Private messages wait on purpose.** They are where harassment and grooming
happen out of sight, so they carry the heaviest safety cost of anything on
the list. They come after the moderation tools have earned trust.

---

## 3. Built for millions, paid for thousands

These are the choices that are cheap to make now and expensive to change
later. They cost nearly nothing at today's size. The expensive machinery
(caches, replicas, splitting the database) waits until a measurement asks for
it, behind interfaces that do not change when it comes.

1. **Ids.** Public ids are random and opaque (have). Internal ids are 64-bit
   from the first table. Nothing exposes a counting id, which would tell the
   world how many people or posts there are.
2. **Every list pages by cursor, with a hard limit.** Never "skip the first
   N", which gets slower with every page (the listing does this already).
3. **Counts are kept, not counted.** Likes, followers and plays are stored
   numbers, updated as things happen (plays already keep a running total),
   never counted row by row when a page is viewed.
4. **Drawings and media live outside the database,** in object storage behind
   a CDN, a network of servers near the viewer. Skribl's S3 store is built
   and tested; switching it on costs money and waits for a yes. Lists never
   read a drawing's payload (the listing already leaves it out).
5. **Slow work goes to a queue.** Notifications, feed updates, emails,
   thumbnails, abuse scanning and deletions are recorded by the page and done
   by a separate worker. A web page never waits on them. It starts as a jobs
   table in PostgreSQL; a background worker on Render costs money and waits
   for a yes.
6. **Feeds start simple, behind an interface that will not change.** First,
   "pull": the Following feed is read from the newest posts of the people you
   follow, on indexes built for it. That is right up to a few hundred
   thousand people. Then "push": each post is written into its followers'
   stored feeds when it is made, with very large accounts still pulled. The
   feed's API stays the same through the change.
7. **Web servers remember nothing between requests.** Sessions are signed
   cookies or rows; anything shared (limits, caches) is in PostgreSQL now and
   a cache server later. So more servers can be added at any time.
8. **Every table is written with its indexes,** and every new query's plan is
   checked in its suite, the way Skribl's listing is timed today.
9. **Deleting is real.** A short undo window, then a job that removes the
   rows and the files. Deleting an account removes its posts, media, likes and
   follows. Skribl's deletion module already works this way and is tested.
10. **Private by default.** Everything posted has a visibility, and nothing
    becomes public as a side effect.
11. **Everything that can be abused has a limit,** per person and per
    address (Skribl's limiter already counts per address, on PostgreSQL,
    across workers).
12. **One versioned API** (`/api/v1/...`) that the site's own pages use and
    native apps will use later.
13. **Times are stored in UTC** and shown in the person's own time zone.
14. **Words live in one place per page,** so translating the site later is
    work and not a rewrite. No translating now.
15. **Errors and slow queries are watched from the first day.** Free tiers
    first; a paid service waits for a yes.

**The stack stays:** Python, Flask and PostgreSQL. Instagram grew to hundreds
of millions of people on Python and PostgreSQL. At that size the problems are
the shape of the data and the work, which is what the list above is for, not
the language.

---

## 4. Where it runs

Today: one Render Starter instance, SQLite for tests, PostgreSQL in CI and
on the live demo. As it grows, roughly in this order, each step costing money
and so waiting for the owner's yes with an estimate (WORKING-AGREEMENTS,
"Spending"): object storage and a CDN for media; a background worker; a
bigger database; a cache server; more web servers. None are needed for
phases 1 and 2 with a few hundred people.

**The setup Cal recommends for the long run (Nov 10, asked by the owner):
Render and Cloudflare.** Render keeps running the app and its PostgreSQL
(no server to patch or back up by hand; the harness and the deploy already
target it), with a background worker added when the job queue arrives.
Cloudflare holds the domain (its registrar sells at cost), its DNS, the CDN
in front, R2 for drawings and music (S3-compatible, so Skribl's S3 store
works with it, and no fees for downloads), and Email Routing for a free
hello@ address. A sending service (Resend or Postmark) comes with the
emailed sign-in link, and Sentry's free tier watches for errors. A rented
server would be cheaper on paper and is a second job: no. Prices were given
to the owner from memory, flagged as such (this container cannot reach those
sites): roughly $15 to $25 a month plus the domain at first, $50 to $100 a
month at thousands of people. Each step waits for the owner's yes.

Asked again on Nov 10 ("Is it cheapest to keep Render?"), and checked by a
web search this time (Fly's own pages; 2026 price round-ups for Render and
Railway, whose pages could not be read from here): yes, for a setup with no
server to keep by hand. The demo is about $13 a month (Starter $7, Postgres
Basic $6). Fly's app would be cheaper, but its managed PostgreSQL starts at
$38 a month; Railway meters an app and its database at about $15 to $22,
and the bill moves; Render's free plans sleep and expire (the free database
already did once). Worth asking again at thousands of people, or a bill
near $50 to $100.

**A deploy's health check, the packages, and backups (Nov 29: the owner's
"All yes but don't do anything that might cost money", to an outside
review).** None of it changes a plan or a bill.
- **The health check.** Render's **Health Check Path** is `/healthz` (the
  service's Settings, Health Checks; a setting, not a plan). A deploy whose
  site tables did not come up to date then waits, with the one before it
  still serving, instead of taking the traffic while the site's sign-in rests
  (START-HERE.md, "Running it", says what it asks).
- **The packages, once a week.** `.github/workflows/packages.yml` reads
  `constraints.txt` with pip-audit for known security holes and opens one
  issue when it finds one (a standard runner on a public repository: free).
  The fix is a pull request that moves the pin.

What Render keeps of the database, read on Render's own pages (Nov 29):
- **Everything is in it.** Accounts, posts and drawings, their photos and
  their music too (the live demo's media backend is `inline`), so putting the
  database back puts the whole site back.
- **Any moment in the past three days** (seven on a Pro workspace) but the
  last ten minutes: the paid database's point-in-time recovery. The free
  database has none, one more reason never to move to it.
- **Putting it back:** the database's Recovery page, Point-in-Time Recovery,
  Restore Database; name it and pick the moment. Render makes a NEW database
  beside the old one, which keeps running untouched. Once the new one says
  Available, look at it, then put its Internal Database URL in the web
  service's `DATABASE_URL` and deploy. While both exist, both bill, so the old
  one goes once the new one is right, with an export of it first.
- **A copy to keep:** the same page's Create export makes a logical backup to
  download, kept seven days on any plan. One before anything risky (a plan
  change, a big migration), and now and then one kept off Render.
- **Never delete the database without an export first.** Render keeps no
  backup of a deleted database.

---

## 5. The phases

Each phase ends with something people can use, tested the way everything
here is tested (a check shown red before it is believed).

- **Phase 0, now.** This layout, and the owner's B: Skribl's Gallery card as
  a piece any page can embed, used first by the stand-in's Skribls tab. It is
  the first building block for both doors. *Have (after v330):* the whole
  Gallery section, `skribl_gallery_section()` with `skribl_gallery_assets()`
  (docs/INTEGRATION.md, "Skribl's own Gallery on your page").
- **Phase 1, foundations.** The site's skeleton (`social/`), mounted on the
  demo at an address of its own, with Skribl mounted inside it as a host;
  accounts and sign-in; profiles with a drawn avatar; posts with skribls;
  report anything, the admin's queue, block; the legal pages in draft; media
  to object storage (when said yes to).

  **Its look, the owner's "all yes" on the mocks (Nov 10):** A, Sketchbook
  (the tokens the Gallery, the Library and the editors' sheets already wear,
  plus a pen's touch); a rail down the left on a desk, a bar along the
  bottom on a phone; Make opens a small sheet with two doors, Draw and Flip;
  faces that are skribls and draw themselves once on a profile; a post that
  starts by itself on its own page (sound off, never under Reduce Motion);
  and a first visit where Blooby draws his card above the newest skribls.
  The mocks: https://claude.ai/artifact/6uHGpDeSxheJusXK8iqL1N.

  **One Skribl, shared.** A drawing made in the Pad is a skribl on the site,
  and the site's people are the people the Pad posts as. So `social/` is a
  package the host process plugs in beside Skribl (`init_social(app)`, at
  the top of the address since Dec 21), not a second Skribl: one database, the site's tables
  under their own names (`social_...`) with their own migration chain, so
  Skribl's chain and Skribl alone are untouched. It still reaches Skribl only
  through the public seams, and Skribl never imports it.

  **The build order, one piece at a time, each something to look at:**
  1. *The frame, read-only.* `social/`: the Sketchbook look, the
     bar and the rail, Home as the first visit (Blooby's card above the
     newest public skribls), Explore as the Gallery section, Make's sheet
     into the Pad and Flip. No accounts yet, so no You.
  2. *Sign-in.* Accounts with passkeys and an emailed link, 13 and over;
     the site's people become the people the Pad posts as. Asks first: the
     email service (it may cost), and the domain (passkeys are tied to the
     address they are made on). *The owner's "all yes" (Nov 10):* built on
     the demo's address first, for invited people (their passkeys are made
     again after the move to the domain); passkeys alone first, the emailed
     link once an email service is picked and its price compared;
     invite-only until a lawyer has read the terms.
  3. *Profiles and drawn faces.* "Draw your face", a face that draws itself
     once (a small new Skribl piece, the face player), the person's skribls.
  4. *Posts.* Words and a skribl, posted from the site; a post's own page
     that starts by itself; the ⋯ with Report.
  5. *Safety.* Report anything, the admin's queue, block; the legal pages
     in draft.
  6. *Media to storage.* When the owner says yes to its cost.

  *Built and live on the demo by Nov 10: pieces 1, 2 and 3 (section 9).
  Piece 4 is next.*
- **Phase 2, the social core.** Follow, the Following feed, comments and
  replies, likes, in-app notifications, mute. *Comments and their answers
  built Nov 12 (section 10); in-app notifications (Activity) the same day
  (section 11); likes Nov 13, their dots on the line and the hearts that
  rise from them the same day (section 12); follows and Home's Following the
  same day (section 13).*
- **Phase 3, growing.** Search and tags, push and email notifications, reply
  with a skribl, repost, invite links.
- **Phase 4, creators.** Editions, rights and prints, the co-op (FUTURE 6ag).
- **Later.** Private messages, other networks, native apps, "For you".

Pad and Flip keep evolving through all of it. They are why anyone comes.

---

## 6. What does not change

Skribl Pad first: watching a drawing come alive is the point of the whole
site. Powerful, playful, simple and kind, in every phase; kind especially
where safety is concerned (nothing a person makes is lost by mistake, and a
person is never blamed by the words on the screen). Pad and Flip move
together. Skribl stands alone; the site borrows it like any other host. Every
change is checked, and every check is shown red first.

The owner, Nov 10, the evening the first person joined: "Don't lose track of
our roots and evolution of kindness and our 4 pillars. Keep our vision." So
every piece, its mock and its PR answer two things in plain words before it
is built and again when it is shown:

- **The roots:** what it does for watching a drawing come alive (a face that
  draws itself, a post that starts on its own page, the drawing as the
  biggest thing on the screen). A piece that does nothing for it says so,
  and why it is still needed.
- **The four pillars, kind first:** one line each for kind, powerful,
  playful and simple. The owner, the same evening: "Make it make sense.
  Simple and kind means intuitive and fun." So simple is checked as "would a
  person get it without being told?", and kind as "does it feel good to
  use?", not only "is it short?" and "is it polite?". Kind is checked on the hard paths, not only the happy
  one: what a person sees when something does not work (the words never
  blame and always say what to do next), when they are new, and when they
  want to leave (nothing they made is lost by mistake, and going is easy).

The first evening showed where kind gets lost: a sign-in page that said "No
passkey was picked" to someone who had not joined yet, and instructions that
called an invite code a passkey. Fixing those words comes before new
screens.

---

## 7. The honest part

- **Moderation is a job for people, every day, forever.** Code makes it
  possible; it does not make it happen. Someone has to read the reports.
- **A lawyer reads the terms and privacy policy before public sign-ups,** and
  the child-safety reporting and DMCA agent are set up first. Cal can draft;
  Cal cannot sign off on the law.
- **A network needs people** (FUTURE §7). The first few hundred matter more
  than the millionth.
- **Cost grows with use.** Each step in section 4 is asked about first.

---

## 8. The owner's decisions

The owner answered "all yes" on Nov 10: every default below is the decision.

1. **Three layers:** the site is its own app, `social/`, beside Skribl, and is
   a host of Skribl through the public seams only. Not grown inside
   `examples/host_app`. *Default: yes.*
2. **The stand-in at /host stays the skribls.net stand-in;** the site gets its
   own address on the demo until it has a domain. *Default: yes.* The
   address, the owner's yes (Nov 10), was /social on the demo
   (skribl-live-demo.onrender.com/social) until it had one.
3. **Name and domain:** the owner's call. *Default: "Skribl" for now, domain
   later.*
   **A domain is best bought before sign-in is built (phase 1).** Passkeys
   are tied to the address they are made on, so passkeys made on the demo's
   address would have to be made again after a move; a Home Screen icon
   saved from the demo stays tied to the demo's address too; and the emailed
   sign-in links are best sent from the site's own domain. What the owner
   sets up then: the domain itself (auto-renew and two-step sign-in on the
   registrar's account), the domain added to the Render service (Render
   shows the DNS records to add and makes the HTTPS certificate), the site's
   own addresses in Render's Environment (`SKRIBL_SOCIAL_HOSTS`: the domain,
   and the demo's name while people move over), and later the email
   service's few DNS records. What Cal sets up: the site answering
   at the top of the new domain while the demo keeps its own address, and
   the checks that both answer (built Nov 11 for blooby.app: "The move to
   blooby.app", below).
4. **Sign-in:** passkeys (Face ID, Windows Hello), with a link by email for a
   new device; no passwords to leak. Sending email needs a service (a free
   tier is likely enough at first; asked at phase 1). *Default: yes.*
5. **Minimum age 13.** *Default: yes.*
6. **Private messages later,** not in phases 1 to 3. *Default: yes.*
7. **The phase order above,** B first. *Default: yes.*
8. **No public sign-ups before** a lawyer has read the terms and privacy
   policy and child-safety reporting is set up. Building and testing with
   invited people can start before that. *Default: yes.*

**And one more, asked later the same day.** The owner: "can we try to
duplicate skribls.net? ... or should we just build our own. maybe just
building our own would be better." Then "all yes":

9. **Build our own, not a copy of skribls.net.** A saved page holds only the
   outside of a site (its look and its scripts); the accounts, database,
   feeds and moderation run on its server, so a copy saves the easy part and
   none of the hard part. A copy would also bring its problems with it (the
   ones docs/SKRIBLS-NET.md records), would make the scale rules in section 3
   a retrofit, and is not ours to make: someone else decides what happens on
   skribls.net. Features belong to no one, so its saved pages stay welcome as
   a checklist of what a page needs, and they keep the drop-in door tested
   through the stand-in. Phase 1's mocks start from Skribl's own look.

---

## 9. Built: phase 1, piece 1, the frame

The site's frame, read-only, in the owner's A (Sketchbook). `social/` is its
package: `init_social(app)` in
`social/__init__.py`, its pages in `social/templates/social/`, its own files
in `social/static/`. The demo's `app.py` plugs it into its own app right after
`init_skribl`, so the site and the Pad share one Skribl and one database.
`SKRIBL_SOCIAL=0` leaves it out, and a site that cannot start is logged and
left out: the demo never depends on it.

| Where | What it is |
|---|---|
| `/` | **Home.** For now the first visit, for everyone: Blooby draws his card (How it works' own Flip, in Skribl's own player, resting finished under Reduce Motion), "Drawings that draw themselves", **Make a drawing** (Make a skribl until Dec 9) and **Look around**, and the newest public skribls under it, in Skribl's own Gallery section. |
| `/explore` | **Explore:** Skribl's own Gallery section, New and Hot, search, Report, Load more. A card opens the drawing's page here from anywhere on it (`/b/<id>`, on to its post where it is a post's; "Every card opens its post", below). |
| Make | Not a page: a small sheet with two doors, **Draw** (Skribl's Pad) and **Flip** (Skribl's Flip), from the bar on a phone, the rail on a desk and Home's button. |

A phone has a bar along the bottom (Home, Explore, Make; You comes with
sign-in; Explore is the Gallery since section 16's step 3), a desk a rail
down the left (the wordmark in the accent purple, Home, Explore, Make), and
the page you are on was marked by a pen's line under its name (since Nov 29,
a ring: below). SINCE NOV 15 (the
owner's G: "Can all icons look the same size - bigger", then "I like g") the
phone's bar is its icons alone, no words under them (each place's name still
its accessible name), your face round and 32 across, Make's purple round
and 44 across since Nov 29 (the owner's B: the height of Home's Flows button,
1.7 times the icons beside it, its pen grown with it and set in the circle's
middle; DECISIONS, "Make, the bar's one action, at 44"), and
the line drawings (the house, Blooby, Sign in's person) at 92% of the 28px
square they first filled, the house 25 x 24 of ink and Blooby 23 x 26 (the
owner: "Home and gallery (unselected) look a little big"); Blooby lit on the
dark bar is drawn at 96%, where his black line is lost to the ground
(DECISIONS, "The bar: Home and the Gallery at 92%"). SINCE NOV 29 the page
you are on stands in a ring of the brand's purple at its icon's feet (the
owner's picture and "B tapered ring, draws itself, yes on desk"), on a
phone's bar and a desk's rail alike, where the pen's line was: its back
passes behind the icon 2px clear of it, its ends taper as they go behind, and
it draws itself as the page comes in (social.js fits it to each icon;
DECISIONS, "The ring the page you are on stands in"). The desk's rail keeps
its words, with no line under them. UNDER A WORD (a profile's chosen tab, the
welcome's "draw themselves") the mark is the owner's own flourish since the
same day ("all yes for the lines under words"): a long stroke, a hairpin back
and a little zigzag, read off their picture, its ends lifting like the ring's,
drawing itself in the order it was drawn in 0.3s (`_flourish.html`, made by
`harness/tools/make_flourish.py`; DECISIONS, "The owner's flourish under
words"). SINCE DEC 23 THAT MARK IS THE TONGUE (the owner, of the traced one:
"It looks fake/inauthentic"; then "A"; section 151): a brush stroke drawn
once through the real Pad and kept as the Pad recorded it, thin where it
starts and full at its round tip. Light and dark
followed the device here; since Settings (section 14) the site wears
Skribl's own one choice, for Blooby, Pad and Flip alike.

It reaches Skribl only through the seams any host uses: the in-post player's
and the Gallery section's macros, Skribl's signature (now documented for every
host, docs/INTEGRATION.md), `skribl_asset()`, and the addresses of the Pad and
Flip. It imports nothing from the `skribl` package, and Skribl never imports
it. Its pages carry their own security policy (every script a file), and ask
for Skribl's fade between pages, so going into the Pad and back is a fade, not
a cut. Pad and Flip are unchanged: Make opens them as they are.

`harness/verify_social.py` holds all of it through the demo's own server, and
DECISIONS.md ("The site's frame at /social") says what each check was shown
red by. Not yet, on purpose: accounts and You, posts, and tables (when they
come, named `social_...` with their own migration chain).

### Built: piece 2, sign-in (invite-only, passkeys)

The owner's answers, built: on the demo's own address for invited people
(each passkey keeps the address it was made on, and nothing names a host, so
after the move to a domain people make theirs again), passkeys alone (no
email yet), 13 and over, invite-only.

| Where | What it is |
|---|---|
| `/join#<code>` | **Join**, from an invite link: a name, a handle, "I'm 13 or older", a passkey; signed in. The code is after the `#`, which a browser never sends to a server, so no log holds it: the page posts it to `/join/check`, then `/join/options` and `/join/verify`. A link that does not work (used, run out, revoked, never made) gets one kind card, and the server one answer. |
| `/signin` | **Sign in with a passkey**: nothing typed (`/signin/options`, `/signin/verify`). Sign out is a button (`/signout`); so is **Sign out everywhere** (`/signout/everywhere`). |
| `/you` | **You**: name and handle, the passkeys (add another: `/you/passkeys/options`, `/you/passkeys/verify`; rename and remove: `/you/passkeys/<key_id>/rename`, `/you/passkeys/<key_id>/remove`, never the last), signing out (and each of your other devices, listed: `/signins/<public_id>/out`, section 144), and **Delete my account** (`/you/delete`). In the bar on a phone, at the rail's foot on a desk, once signed in; Sign in in its place before. |
| `/invites` | **Invites**, admins only (a 404 like any missing page to anyone else): a join link (once, 14 days), a recovery link for a named person (`/invites/recover`: once, an hour, adds a passkey to their account), the unused ones, revoke (`/invites/<invite_id>/revoke`). |
| `/recover#<code>` | **A recovery link**: names whose account it is for (`/recover/check`), makes a passkey there and signs in (`/recover/options`, `/recover/verify`). The stand-in for an emailed link until there is email. |

**The first person.** `SKRIBL_SOCIAL_FIRST_INVITE` is an invite code (not a
passkey: the passkey is made by the phone or computer the person joins on)
that works as a join link only while the site has nobody, and makes that
person an admin;
from a shell, `flask --app app social invite --base https://...` prints a join
link and `flask --app app social recover HANDLE --base ...` a recovery link
(the way back for an admin who lost every passkey). `.env.example` says how.

**Tables of its own.** `social_people`, `social_passkeys`, `social_invites`,
`social_challenges`, `social_rate_events`: 64-bit keys that never leave the
server, a random public id for every person (`site:` and 26 letters and
digits, what Skribl stores as the author, stable for ever), every index
written with its table, an invite's code kept only as a hash. Their chain is
`social/alembic.ini` (`social/migrations`, stamped in `social_alembic_version`;
Skribl's chain is untouched), run once per start by `gunicorn.conf.py` before
any worker, since Render reads its start command and not the Procfile, and
gunicorn is what both start. A chain that fails is logged and the demo serves
on, the site's sign-in resting (a kind 503) until its tables are there.

**One Skribl, shared.** While somebody is signed in to the site, the Pad and
Flip post as them, and the Gallery names them (name and @handle); while
nobody is, the demo's own identity is asked as before. The site hands both
to Skribl through the seams any host has (`current_user_id`, the author
resolver), composed in app.py, and only where Skribl's CSRF is on.

**Safety, in short.** py_webauthn checks every passkey (discoverable, user
verification required, the sign count stored and checked, a challenge for
one browser used once, the relying party and origin the request's own). The
site's own cookie is signed, HttpOnly, SameSite=Lax, Secure over HTTPS, and
made again at sign-in; every request checks the person's sign-in generation,
which "Sign out everywhere" moves on. Every state-changing request carries
the site's token and its own Origin. Sign-ins, joins and link checks are
limited per address, an invite's tries per invite and an admin's links per
admin, in the database. Deleting an account deletes the person, their
passkeys and their invites.

**Not yet:** the emailed link (an email service, asked first); a list of
signed-in devices (since built: section 144, Dec 20); a short undo before an account is deleted (rule 9's undo
window waits for the job queue); and an account's skribls going with it,
which needs a seam Skribl does not have yet (docs/INTEGRATION.md documents
deleting one post by its id, not an author's all): until then the delete
page says the skribls stay, and to delete them in the Library first (since
built, with the seam: section 128, Dec 16). The
two follow-ups from its review were made on Nov 11 (the owner's yes): the
limits now write a try first and count it after, so no more than the limit
are ever let through, even at the same instant; and a passkey can be made
and used only at the site's own addresses, once SKRIBL_SOCIAL_HOSTS names
them (unset, each request's own, as before). The move to a domain sets that
list, before anybody makes a passkey at the new name.

`harness/verify_socialauth.py` holds it all through the demo's own server,
with Chromium's own virtual authenticator; DECISIONS.md ("Sign-in at
/social") says what each check was shown red by.

### Built: piece 3, profiles and drawn faces

The owner's "all yes" on the profile mock (A) and "Faces that draw
themselves", built without what does not exist yet: no follower, following or
play counts (follows are phase 2, and counts are kept, never made up), no
comments, no pinned skribl.

| Where | What it is |
|---|---|
| `/@<handle>` | **A profile**, any case of the handle: their face, big, in a circle, drawing itself once (Skribl's face player, in 2, 3 or 5 seconds, their own pick, section 149; finished and still under Reduce Motion); their name, @handle and a few lines about them (plain text, 160 characters, 4 lines, nothing invisible or turned around, no links), and under them their one link if they have one (section 131); Share; and their public skribls as Skribl's own Gallery section, newest first, New and Hot and search within them, paging by cursor (since the map's step 4, their tabs in its place: section 16). Your own adds **Edit profile**, **Draw your face** (**Redraw my face** once you have one) and **Settings**, the word with the gear (section 14). Nobody by that name, never made or deleted, is one kind 404. |
| `/you/edit` | **Edit profile**: your name, a few lines about you and your link (section 131), a form that works without a script, the server's limits said kindly under each field. |
| `/you/face` | **Draw your face**: the real Pad over your profile, in its face mode (`?compose=1&face=1`, through `lib/composehost.js`: square, a face's words, no Flip), and "Use this face" sends the drawing here (JSON, the site's token). The site posts it through Skribl's `create_post`, UNLISTED, in the same transaction as your row that names it; a redraw deletes the old one through `delete_post`. |
| `/you` | **Settings** now (the gear's): since section 166 a list, Theme's switch and a row for each place, which says what it is set to. |
| `/you/<any(invite, notifications, watching, posts, people, passkeys, 'signed-in'):place>` | **A place of Settings** (section 166; `social/places.py`): `notifications`, `watching`, `posts`, `people` (muted and blocked), `passkeys`, `signed-in`, and a member's `invite`. |

**You is your profile.** The bar's You and the rail's foot lead to
`/@<handle>` and wear your face, still and small; before you have
drawn one, an empty circle, never a stock silhouette: on your own profile it
says "Draw your face" and opens the Pad, and to anybody else it is empty.
Somebody else's profile marks no place in the bar. A Gallery card shows a
person's face (still) once they have drawn one, and their initial before,
as the card shows any author without a picture; its name links to their
profile everywhere the Gallery is, Skribl's own pages too.

**What Skribl gained, for every host** (docs/INTEGRATION.md, "A face that
draws itself"): the face player (`skribl_face()` and `skribl_face_assets()` in
`skribl/_skribl_face.html`, `face.css`, `lib/face.js`); the Pad's face mode
(`face=1` beside `compose=1`; Flip has none and is unchanged); the in-post
player's draft without its chrome (`chrome=false`); the Gallery section's
`author` and the listing's `visibility=public`; and two keys the Gallery card
reads from the author resolver, `url` (said before, not used by the site) and
`face`.

**Data.** Four nullable columns on `social_people` (`bio`, `face_id`,
`face_w`, `face_h`; migration `fa82723cacc4` on the site's own chain, with its
downgrade). No new index: a profile is found by `handle_key` and an author by
`public_id`, both indexed since piece 2. Deleting an account deletes its face
through `delete_post` and its bio with its row; its other skribls still stay,
as piece 2's confirm says (until section 128, Dec 16: they go with it now).

**Not yet:** a pinned skribl (it needs a place on the person and a way into
Skribl's Gallery section to show one card first; next; since built as a
pinned post, section 40); counts; a face
deleted from the Library leaves its circle empty (the site cannot ask Skribl
whether a skribl is still there through a documented seam).

**An empty profile says it in its own words** (the owner's yes, Nov 10): to
its own person, "Nothing here yet. Your skribls show here when you tick Show
in the public gallery as you post, or later in your Library."; to anybody
else, "No skribls here yet." (the Gallery section's `mine`, beside
`author`). Since the map's step 4 each tab says it in its own words
(section 16).

**A face from a skribl you made** (the owner's "all yes" on mock A, Nov 11).
Change my face (Add your face before there is one, and the empty circle)
raises Your face, Make's own sheet, with two doors (three since Trace a
photo, below): Draw a new one (the Pad, as before) and Use one you made. That lists your skribls (yours alone, the
link-only ones too; Pad drawings, never a Flip or the face you have), or opens
a .skribl file you saved, then places it in the circle: drag it (a finger,
the pointer or the arrow keys), size it (the slider or a pinch), and Use this
face. It is kept as a face of its own, through Skribl's `lib/faceframe.js`
(docs/INTEGRATION.md, "A face from a drawing you already have"): a new square
drawing with its own card, posted unlisted as any face is. The drawing it
came from is never changed. A Flip, or a drawing with a picture under it, is
said kindly where it was picked ("not yet"), and the picker stays. Not yet: a
Flip as a face (one that moves), and a face from a drawing with a photo.

**Trace a photo** (the owner's "all yes, build A", Nov 11, after asking
whether a person could upload a photo, or have Skribl draw one from it).
Your face's third door, between the other two: the device's own photo
picker, then the Pad with the photo faint under the canvas (40% to start), a
guide to trace in your own lines. Only the lines are kept: the Pad leaves
the photo out of the face and its card, and the site drops one sent anyway
(profiles.py). In face mode any photo is a guide, which closed the side door
where a photo under a face was kept with it. Why not a photo, or a drawing
made from one: a face that draws itself is the site's signature, a photo of
a teenager's face is the riskiest thing a 13-and-over site can hold, and a
drawing made by a machine would replay a performance nobody gave.
docs/INTEGRATION.md, "A photo to trace".

**A face fits the circle, and Edit this face** (the owner's "all yes", Nov
11, after a traced face did not fit: "there should be a way to adjust the
size so it fits in the circle. also, maybe you should be able to edit it
after it's done"). Whatever the Pad hands back, drawn, traced or edited, goes
to the circle before it is kept: it starts with ALL of the drawing inside
(Skribl's `lib/faceframe.js` fit), and is dragged and sized as a skribl you
made is, then Use this face. Back from the circle is the Pad again, the
drawing still in it, and the photo under it again if it was traced. Once
there is a face, Your face's first door is **Edit this face**: the face back
in the Pad (Keep drawing, then add, undo or erase), then the circle. A drawing
the circle cannot take is kept as it was drawn. The Pad over the page is
`social.js`'s `SocialPadOverlay`, one controller for a face and, next, a post.

**Your face first, drawn in our pen** (the owner's "all yes" on mock C, Nov
11: "do you think those icons represent skribl ... the 4 in a column look
kinda weak"). The face you have leads Your face, the sheet's one big door,
and draws itself again each time the sheet rises (a still under Reduce
Motion); before there is one, the empty circle leads, Draw your face. The
other ways sit side by side under it as tiles. Their icons, and the bar's
Home, are drawn in the signature's
pen (`_icons.html`): faint is what is already there, solid is your new line,
in the small violet ink on the note's tint; each draws itself once as the
sheet rises. Make's sheet joined the family the same day (the owner's "all yes" on its
mock C): Draw and Flip side by side as equals, the Pad and Flip being siblings,
each with its icon in the same pen (your line across a blank page; onion skin,
as Flip shows it), its name, and the line that says what it makes.

**Explore's icon is Blooby holding up a bloob** (the owner, Nov 12: "How
bout a blooby icon? ... You're exploring bloobs, right," then "I do like
g"): his head over a drawing on its card, his hands on its corners, from his
own drawing. Drawn in the bar's colour away from Explore, as Home is; lit
up in his colours on Explore's own page, in either theme (his purple the
wordmark's, `--brand`; his ink, blush and the card's paper `--blooby-ink`,
`--blooby-blush`, `--blooby-paper`). `harness/verify_social.py` section 2
holds both, and his purple at 3:1 or more on the bar.

`harness/verify_socialprofile.py` holds it all through the demo's own
server, faces drawn through the real Pad with a pen; DECISIONS.md ("Profiles
with drawn faces at /social") says what each check was shown red by.

### Built: piece 4, posts

From the approved mocks (Home's composer and feed, "A post", the ⋯ sheet)
and the owner's "all yes" to piece 4's choices (Nov 11). `social/posts.py`:

    /                     Home, signed in: everyone's posts, newest first
                          (Following came with phase 2; Home's box, "Say
                          something, then draw it…", went on Nov 14: Make is
                          the way to post). Signed out, the first visit.
    /posts                a post: the words and the drawing (JSON)
    /home/more            the next page of the feed, for Load more (JSON)
    /p/<id>               a post's own page: its drawing plays by itself
    /p/<id>/delete        your own post, gone: its words and its drawing (JSON)
    /b/<skribl_id>        a drawing shown outside a post, on a page of its own;
                          where every gallery card on the site opens
    /b/<skribl_id>/delete         your own such drawing, gone (JSON)

**A post is a drawing and words** (the words optional, up to 500
characters). Draw and Flip open Skribl's editor over Home in compose mode;
its Add hands the drawing back, and the composer shows it in the in-post
player, the same player the post will have, with Edit drawing and Remove.
Post sends both: the skribl through `create_post` and the site's row
(`social_posts`, on the site's own chain) in one transaction. The skribl is
unlisted (reachable by its link, listed nowhere but the site); its title is
the post's first words. NO GALLERY TICK since Nov 19 (the walkthrough's
mocks, choice 2, the owner's "all yes"): the composer asked the editors for
"Show in the Skribls gallery" (`?gallery=1`), which fed Skribl's own
gallery, a page the site has no door to, and said "Off, it shows in your
post only" where the site's Gallery shows every post's drawing. The Pad's
sheet still asks "Viewers start at"; the route still keeps a payload that
says public, as the posts made with the tick are. AND THE EDITORS' MENU
INSIDE A POST has no Library and no Public gallery (choice 1): they took the
frame to Skribl's own pages and the drawing on the canvas with it, nothing
asked (docs/INTEGRATION.md, "Nothing in the editor's ⋯ menu leaves your
composer without asking"). A press on Post with nothing said or drawn says so.

**A post can be its words alone** (the owner's "I like your pick", Nov 16, to
A on the words-only mock: "a person should be allowed to post without a
drawing or flip"), as a comment can and a quote of words alone. Post works
once there are words; the post has no drawing and no quote (`skribl_id` is
None, `is_quote` false), and its card is its words and its row, with no empty
drawing box, so it takes little room beside the drawings around it. Its page
is its words and the comments under them. The Gallery, which holds drawings,
never shows it. The database's rule says a post has a drawing, a quote or
words (`ck_social_posts_drawn_quoted_or_said`, revision 7db36bfedef0); going
down past it refuses while a post of words alone is there.

**The feed** reads its drawings' sizes, lines and plays through Skribl's new
`describe_posts` (docs/INTEGRATION.md, "Reading them on your server"), one
query a page, for the person looking; each card is still until tapped. Load
more brings the next page in place, paged by a cursor that names no internal
id.

**A drawing shown outside a post has a page of its own**: one posted from
the Pad on its own page (Make's Draw) and shown in the gallery
(`/b/<id>`: its drawing plays by itself, its ⋯ and its Delete, its
author's alone, and since phase 2 its comments, section 10; More from its
author's posts and drawings stood on it until the Calm Post Page, Nov 20,
section 23). From Nov 12 (the owner's "all yes" to A, of Home
saying "No posts yet" while Explore was full) such a drawing was on Home
too, among the posts. Since the map's step 3 Home holds posts only (section
16, decision 2): the drawing stays on its own page and its maker's page
(and on More from until Nov 20, which read it through Skribl's
`list_public_posts`: docs/INTEGRATION.md, "A feed of your own people's
drawings"). A post's
drawing's page is the post's. `harness/verify_socialposts.py` section 9
holds it.

**Every card opens its post** (the owner, Nov 13, from the phone: "Show me
where you click or touch to go to post view? It's not clear. I thought on
card?"; the rule said yes to on Nov 12, "anywhere on the card should open the
post and clicking on the player should make it play"). On Home's cards the
line under the drawing ("Drawn in 16 sec · watching at") and the space around
the drawing open the post too, as the rest of the card did (`posts.js`); the
speed and its choices, the heart, the scrubber and the loop keep their own
taps. Explore's cards, a profile's Skribls and the first visit's newest were
Skribl's own Gallery cards (none is on the site's pages now: Explore's and a
profile's are the site's own tiles since the map's steps 3 and 4, and the
first visit's are the Gallery's six newest since Nov 14), and they open where the site says, through
Skribl's seam for it (`skribl.set_card_url`, docs/INTEGRATION.md "Where a
Gallery card opens"; the demo's `app.py` sets it for the site's own pages):
`/b/<id>`, from anywhere on the card that is the card's own, by Home's
rules, with the title a link to it and the ⋯'s Open going there. One address
serves every card: `/b/<id>` takes a post's drawing on to its post for
anybody who may see it (and is as gone as the post to anybody else, naming
nothing), and sends a drawing by somebody not on the site, which has no page
here, to Skribl's own page for it. Skribl's own `/gallery` is as it was.
`harness/verify_socialposts.py` section 12 holds it: Cal's tap map as rows,
read since Nov 14 on Skribl's `/gallery` given the address the site's pages
gave (no page of the site holds Skribl's section now).

**A post's own page** plays its drawing by itself, at the author's speed,
sound off until the viewer turns it on, and never under Reduce Motion (the
player's own `play()`: docs/INTEGRATION.md, "A post's own page can start
it"). Its author, its words, when (in the person's own time), its plays,
Share (and Make your own until Nov 14, when it came off: the owner's "Yes,
remove it", as it was the bar's Make by another name, which stays in the bar
and the rail); Comments' place kept ("Comments open soon"; since
phase 2 the comments themselves, section 10); on a desk, the drawing on the
left and More from its author beside it, each tile the drawing alone, cut out
of its share card as Skribl's face macro does (More from went with the Calm
Post Page, Nov 20, section 23; a draw-back's tile is that plate now).

**The ⋯ sheet**, as the mock drew it: Copy link, Share…, and Report this
post (and since piece 5, signed in, Block @them), or on your own Delete
post. Report rises as a sheet of its own (since piece 5 into the site's own
queue, below). Delete asks once and takes the words and the drawing.
Deleting an account takes its posts the same way. Since Nov 14 its rows are
one card, the risky ones a card of their own, with no Cancel ("A list of
choices is one card", at the end).

`harness/verify_socialposts.py` holds it through the demo's own server.

### Built: piece 5, report and block

From the Safety mock and the owner's "all yes" (Nov 12): report anything;
block both ways, quietly. `social/safety.py`:

    /report                     a report of somebody, a post, or a drawing
                                shown outside a post (JSON), from anybody who
                                can see it, signed in or not
    /@<handle>/block            block them (JSON)
    /@<handle>/unblock          lift your block (JSON from a sheet; a form
                                from Settings or their profile)

**Report anything.** A profile's ⋯ (beside Share, never on your own) says
Report @them and, signed in, Block @them. A person has their own reasons:
spam or a fake account, abusive or hateful, pretending to be someone, under
13, a child's safety, something else. A post's and a drawing's Report has the
Gallery's reasons and a child's safety, and goes to the site's own queue
(`social_reports`, on the site's chain), no longer Skribl's. A report is a
row, never an action: nothing is hidden because somebody reported it. Who
sent it is kept for the admins' eyes only, and one reporter makes one row for
one thing. Skribl's own report sheet (Explore's tiles, a drawing's link page)
offers a child's safety too, into Skribl's queue, where
`python -m skribl.takedown --reports` lists those first, with a word about the
law (in the US, reporting to NCMEC: the owner's lawyer sets that up).

**Block, both ways and quietly.** From a profile's ⋯ or a post's ⋯, asked
once. While it stands neither sees the other's posts or drawings: Home, a
post's page, a drawing's page. To the one blocked, the blocker's
profile is "Nobody here by that name"; the blocker finds theirs saying so,
with Unblock, and nothing they made. Nobody is told. Settings lists the
people you blocked, newest first, each with Unblock, and only the blocker
lifts a block. Deleting an account takes its blocks; a report naming it
stays, naming nobody.

**A block reaches Skribl's pages** through the two seams Skribl gives every
host for a block list (docs/INTEGRATION.md): a feed filter (the first
visit's gallery's and a profile's Gallery tab's drawings) and a visibility
policy (a drawing's link page, payload and card; the card falls back to its
blank canvas). A host that mounts the site installs both, asking
`social.hidden_authors(viewer_id)` (a block either way, and since the second
part anybody an admin took down, below), as it installs the author resolver;
the demo's `app.py` does.

`harness/verify_socialsafety.py` holds it through the demo's own server.

### Built: piece 5, your Reports, and what taking something down does

The second part of the same "all yes". `social/reports.py`, for the site's
admins alone: anybody else, signed in or not, gets the same 404 as a page
that is not there (Invites' rule).

    /reports                 the open reports, a card per thing
    /reports/down            Take it down (a form)
    /reports/keep            Keep it (a form)

**One queue from two.** The site's own reports (somebody, a post, a drawing
shown outside a post) and Skribl's (what people reported on Skribl's own
pages: Explore's tiles, a drawing's link page), read through the two seams
Skribl gives a host for its own reports page, `list_reports` and
`close_reports` (docs/INTEGRATION.md, "Your own reports page"). A post's
drawing reported on Explore lands on the post's card.

**A card per thing,** a child's safety first, then the newest. A child's
safety's card is ringed, its picture and words blurred until Open it; Keep
it and the link to its page come only once it is opened, and it says what
the law may ask (in the US, reporting to NCMEC: the owner's lawyer sets that
up). Every card says what was reported and whose it is, each reason and how
many gave it, what reporters wrote, and who they are ("somebody signed out",
"somebody on Explore"), seen only here. Settings tells an admin how many
wait.

**Keep it** closes the thing's reports, saying who answered and when, and
hides nothing. **Take it down** hides it from everybody else at once and
closes its reports, Skribl's too. Nothing is deleted:

- A post is gone for everybody but its author, as a deleted one is, and its
  drawing is withheld in Skribl (`set_post_visibility(..., "withheld",
  require_author=False)`, the operator's own state).
- A drawing is withheld in Skribl.
- A person's profile is nobody's to everybody else, and all they made is
  hidden, on the site's pages and Skribl's. They can still sign in, see their
  own with the note, and delete their account; nothing new is shared from
  it (posting answers `taken_down`, said kindly in the post box).

Its maker sees "Taken down: it broke the rules. Only you can see it." on a
post or a drawing taken down, and a person taken down sees it on their
profile. `taken_down_at` on `social_people` and `social_posts` holds it (a
migration on the site's chain). The page has no undo yet; since nothing is
deleted, a takedown can be lifted by hand (`taken_down_at` emptied; for a
drawing, `python -m skribl.takedown <id> --visibility public`).

`harness/verify_socialsafety.py` sections 10 to 14 hold it.

### Built: piece 5, the rules

The third part of the same "all yes": three short pages in plain words,
`social/rules.py`, each saying it is a draft that a lawyer reads before the
site opens to everyone, with the mock's pills between them.

    /terms            Terms: the mock's own words (your drawings are yours,
                      who can join, be kind, when something is reported)
    /privacy          Privacy: what is kept, what is not done, who sees what,
                      and what goes when you leave
    /rules            Community rules: one rule, with an example, for each
                      reason a report can give

Anybody can read them, signed in or not. Join and Settings link all three at
their foot. Privacy says only what the code does: a person's row, the two
cookies (`social_session`, `skribl_csrf`), flood limits counted by a keyed
hash and never the address, a report's sender seen by admins alone. Keep it
true when any of those change. What only a lawyer can say (age, a child's
safety and NCMEC, copyright, privacy law, a contact address, the name) is in
`docs/LAWYER-NOTE.md`, written for the owner's lawyer.

`harness/verify_socialsafety.py` sections 15 and 16 hold it. Piece 5 is done.

**What joining agrees to** (the owner's "all yes" to A, Nov 12, a friend's
read of the lawyer note having asked for it): Join says, just above its links
to the rules, "Joining means you agree to the Terms and the Community rules.
Privacy says what we keep." The person's row keeps which Terms
(`terms_version`, `social/rules.py` TERMS_VERSION: the day those words last
changed; move it whenever they change) and when they pressed Join
(`terms_agreed_at`); both are empty for anybody who joined before, who was
never asked. `harness/verify_socialauth.py` section 2 holds the line and the
row, section 15 its words' contrast.

### The name: Blooby, and its wordmark, blooby.

The owner named the site Blooby (Nov 12: "I like the name blooby and I would
go with 'blooby.'"), in place of "Skribl inside for now" below. The site's
own words and page titles say Blooby, and its wordmark at the top of the bar
and of the rail is blooby. (`social/templates/social/_blooby_mark.html`):
written in Skribl's hand at the skribl mark's scale, the word in the site's
purple, the period in Blooby's blush (the owner: "i actually like the blooby
blush period"). Skribl's own pages keep their name and their mark; "Untitled
Skribl" and a drawing's "skribl" are Skribl's words, and stay.
`harness/verify_social.py` section 2 holds the mark: its two colours read off
each stroke, the word at 3:1 or more, and the line where the old mark's was.

### The move to blooby.app

The owner bought blooby.app (Nov 11; on Cloudflare) and said "all yes" to:
blooby.app opens the site's Home, its pages at /social/... for now (until
Dec 21: section 146); the name "Skribl" inside for now; Cloudflare's proxy off (DNS only), so Render
makes the HTTPS certificate and the rate limits' one proxy hop stays one.

What the app does: the top of every address is the site's Home, and
`SKRIBL_SOCIAL_HOME_HOSTS` says which addresses are the site's own (the
lock, the Pad and Flip saying Blooby, the Library as the Studio, where
`SKRIBL_SOCIAL_MOVED_HOSTS` sends people). `harness/verify_social.py`
section 1 holds the top.

What the owner sets up, once:

1. Render, the service's Settings, Custom Domains: add `blooby.app`. Render
   shows the DNS records it wants and makes the certificate once they answer.
2. Cloudflare, DNS: add exactly those records, each with the proxy OFF (the
   grey cloud, "DNS only").
3. Render, Environment: `SKRIBL_SOCIAL_HOSTS=blooby.app,skribl-live-demo.onrender.com`
   and `SKRIBL_SOCIAL_HOME_HOSTS=blooby.app`, then let it deploy.

Moving people: a passkey belongs to the address it was made at, so each
person adds one at blooby.app with a recovery link. On the old address, an
admin opens Invites and makes a recovery link for the person (themselves
first); the link is opened with `blooby.app` in place of the old address
(`https://blooby.app/recover#...`), which adds a passkey there.
From a shell instead: `flask --app app social recover HANDLE --base
https://blooby.app`. The old address keeps working meanwhile.

**Done, Dec 13** (the owner, with Cal, step by step): Render's Custom
Domains, blooby.app and www.blooby.app (www sent on to blooby.app);
Cloudflare's two CNAMEs, `@` and `www`, to skribl-live-demo.onrender.com,
DNS only; `SKRIBL_SOCIAL_HOSTS=blooby.app,skribl-live-demo.onrender.com`,
`SKRIBL_SOCIAL_HOME_HOSTS=blooby.app`, and last, once blooby.app answered,
`SKRIBL_SOCIAL_MOVED_HOSTS=skribl-live-demo.onrender.com` (section 120); the
owner's passkey at blooby.app from a sign-in link. DECISIONS.md, "Handoff,
Dec 13".

**Locked, Dec 18** (section 134): everybody but the owner sees the splash at
blooby.app, and the Render address sends everyone there; `BLOOBY_LOCK=0` on
Render opens it.

## 10. Built: phase 2, comments

From the comments mock and the owner's "all yes on both" (Nov 12), in the
mock's own classes, sizes and words. `social/comments.py`:

    /p/<id>/comments                  POST: a comment on a post, or a reply
                                      to one at any depth (JSON); GET: the
                                      next page of its comments, for Load more
    /b/<skribl_id>/comments           the same, on a drawing shown outside a
                                      post (below)
    /c/<id>                           a comment's or a reply's own page (the
                                      comment thread, section 18): the way to
                                      it, it as big as a post, its replies
    /c/<id>/delete                    your own comment, gone; or, on your own
                                      post or drawing, anybody's, removed from
                                      it; one with replies under it keeps its
                                      place, so they stay (JSON)

**The comment thread, step 1 (section 18, the owner's yes, Nov 17), changed
what this section first built**: every comment sits in a bubble with its row
under it (Reply and ⋯, the ⋯ "This comment": Copy link, Share…, then Delete
comment, or Remove from my post and Report this comment); "Reply" is the word
wherever the site said "Answer"; a reply keeps the reply it answers, and
every list shows one level, the direct replies to what its page is about,
each with "Read N replies" to its own page, which a tap on it opens too. A
comment or reply deleted while replies hang under it keeps its
place, quietly ("This comment was deleted", or "removed" from the post by
its author), so they stay where they are; with nothing left under it, the
place goes too. Where this section says "answer" below, read "reply"; where
it says deleting a comment takes its answers, read the place; section 18
says what the thread is now.

**On a post's own page** "Comments" and how many stand where "Comments open
soon" was, and **the comment box is an icon** at the heading's end (the owner,
Nov 13: "The comment needs to be an icon not a card. It takes up too much room
sitting there"): a round lilac button, a bubble with a plus, "Say something".
The box is Home's composer in the mock's size (your face, "Say something, or
draw it…", Draw and Flip, and Post), folded away until asked for. On a phone
it rises on Make's own sheet, "Say something to Mira", its field ready; on a
desk it glides open under the heading, the icon lit. Put away (the dimmed
page, a drag down or Esc on a phone; a second click, Esc or a press elsewhere
on a desk), it keeps what was typed for as long as the page is open. With no
comments yet, "Say the first thing" stands where they will be and opens it
too. (SINCE THE CALM POST PAGE, Nov 20, section 23: no heading, no icon and
no "Say the first thing". The answer bar's one line, "Say something…",
opens the box, and on a desk the box opens in that line's place.) The comments come newest first, each with its face, name, a short time
("40m", "2h"), its words or its drawing, Answer and ⋯; twenty a page, then
Load more. **Answers sit one level under a comment, oldest first**:
answering an answer puts the new one under the same comment. Answer opens
the same box for it: on a phone the sheet is titled "Answer Theo", Theo's
words in a line under it; on a desk it glides open under that conversation
("Answer Theo…"), and if that is below what the screen shows the page glides
down to it. Answer again, Esc or Post puts it away. Posted, the box goes as
the comment comes (on a desk in step), and the comment glows a moment in
Activity's landing tint. On a desk the comments sit beside the drawing, in
a panel at the page's right edge on the menu's ground, the drawing in the middle
of what is left and staying put while they are read (Dec 22). Home's card says how many beside the plays ("3 comments", a way to
them), and at none its icon alone, named "Comment" (below).

**On every drawing** (the owner's yes, Nov 12: "Comments on every drawing,
however it was made, so whatever you open has the comment box"). A drawing
shown outside a post, made in the Pad or Flip on their own pages and shown in
the gallery, has the same comments on its own page (`/b/<id>`): the
box, answers, drawing answers, the ⋯ (its maker removes, as a post's author
does), reports, Load more, the count in the row under it (on Home's card
until the map's step 3). They follow its page, which decides who may see it
(public, its maker one of the site's people, no block either way, nothing
taken down but to its maker: `posts.bloob`, one rule for the page and its
comments). A block either way with its maker, the drawing taken down
(withheld) or its maker taken down, and the drawing deleted in the Library:
its page is gone to them, and so are its comments, read, said, answered or
reported. Its maker still sees them on a drawing taken down, with the note,
and no box. Deleted through the site (its ⋯, Delete), it takes its comments
with it, in code, and their drawing answers.

**Easier to open a post** (the same yes: "tap its words, its name line or its
time; the 💬 shows even at zero"). On Home's cards the words and the time are
each a link to the card's own page (a post's; a drawing's too until the
map's step 3); the face, the
name and the @handle still go to the person's page, as everywhere else on the
site (the owner was told: "its name line" kept going to the profile). The 💬
shows even at none: its icon alone, named "Comment", a 44px way to the
comments. Nothing on the card moved: the name's link lies under the @handle
too, so the person's link is the whole name line's 44px as before, and the
time's link, over it, is 44px by reaching down into the room under its line
(toward the words, which go where it goes; on a card with no words the
drawing lies over its last 11px or so and keeps its taps there, so the
time's own tap is 33px tall, the card's ground around it opening the post
too). More from's tiles were whole links already; a profile showed Skribl's
Gallery, not these cards, until the map's step 4 put these cards on its
Posts and Likes.

**Anywhere on a card opens its post** (the owner's addition, the same day,
a plain yes). A tap or a click on a card's own ground opens its page, as its
words and its time do; they stay its real links, for a keyboard and a screen
reader, and the card is not one big link (`posts.js`, a tap on the card's
ground: one that did not land on anything with a job of its own). What has
its own job keeps it: the drawing plays and pauses and never opens the post
(its player stops its own taps, and is set apart besides); the face, the
name and the @handle open the person's page; ⋯ and Share their own sheets;
the 💬 the comments. A press that moved is a drag, and a click that ends a
text selection opens nothing, a link's included; the words select when
pressed and pulled (`draggable="false"` and `user-select: text`, which
Chromium needs to select inside a link at all). Ctrl or ⌘, or the middle
button, opens a new tab. On a desk the card shows a pointer; nothing on a
phone changes.

**Who may comment:** somebody signed in, not taken down, with no block
either way with the author of the post or the drawing; an answer also with
none with the author of the comment it answers, and on what that comment is
on. The route refuses anybody else kindly, and neither the box nor the line
that opens it (its icon until Nov 20) is shown to them. Signed out, the
comments are readable and the line raises
"Say something?", whose Sign in comes back to the page with the box open
(nothing is posted until Post). The
words are a post's: tidied, 500 characters at most, nothing hidden or turned
around; 60 comments an hour a person (`comment` in security.LIMITS). A
comment needs words or a drawing.

**A drawing answer** (the second part; the mock's 6. "Reply with a skribl",
phase 3's, came early with the owner's yes to this mock.) Draw and Flip in
the box (on a phone's sheet as in place) open Skribl's editor over the post
in compose mode (`?compose=1`, no
gallery tick; `lib/composehost.js` through `SocialPadOverlay`, as Home's
composer). Add hands the drawing back, and it waits in the box, in the
in-post player the comment will have, with Edit drawing and Remove, until
Post. It is posted through Skribl's `create_post` in the same transaction as
the comment that keeps its id, UNLISTED whatever the payload says (its link
works, it is listed nowhere), titled by the comment's first words; a comment
needs words or a drawing. On the page it is Skribl's in-post player, 150px
wide in the drawing's own shape with the player's line under it, still and
not even fetched until tapped: the post's own drawing alone plays by itself.
It goes with its comment, its post and its person's account (Skribl's
`delete_post`, as its author), is withheld with its comment when an admin
takes it down, and what is reported of it on Skribl's own link page lands on
its comment's card. A post's own page loads `lib/composehost.js` only for
somebody who may comment; so does a drawing's.

**What is shown, and counted:** nothing by anybody hidden from the viewer (a
block either way, or taken down), nor the answers under it, on the page and
on Home's card alike. A comment's ⋯: your own is "Your comment", Delete
comment; somebody else's on your own post or drawing "Theo’s comment",
Remove from my post and Report comment; anybody else's Report comment.
Delete and Remove go at once (the ⋯ is the asking), the comment fading out
with its answers. Report sends a post's reasons into the site's own queue
(kind `comment`); Your Reports shows its card (whose, its words, a link to it
on its post's or its drawing's page), and Take it down hides it from
everybody but its author, who sees "Taken down: it broke the rules. Only you
can see it."

**Data.** `social_comments`, on the site's own chain (migration
`e4b8c2a91f37`): `public_id`, `post_id`, `person_id`, `parent_id` (always a
top-level comment's), `words`, `skribl_id` (a drawing answer's), `created_at`,
`taken_down_at`; indexed by address, a post's newest first, a comment's
answers oldest first, a person's, and a drawing answer's. Since comments on
every drawing (migration `ded60afbc86d`), a comment is on a post (`post_id`,
nullable now) or on a drawing shown outside a post (`drawing_id`, the
skribl's own public id: the site has no row of its own for it), exactly one
(`ck_social_comments_on_one`); an answer is on what its comment is on.
`owner_id` is whose the post or the drawing is (filled from each post's
author for the comments already there), so deleting an account and a block
never ask Skribl whose a drawing was; indexed too, as are a drawing's
comments newest first. Deleting a comment takes it (a place stays while
somebody's replies hang under it: step 1, above), a post or a drawing its
comments, an account its comments (each a place while somebody else's
replies hang under it) and every comment on what it owned: said in code
(`comments.retire`, `posts.drop_post`, `posts.bloob_delete`,
`accounts.delete_person`), never
left to the schema's ON DELETE CASCADE, which SQLite enforces only where
Skribl's pragma hook is on. A drawing deleted in the Library (Skribl's own
page, outside the site) takes its page, and so its comments, from everybody
at once; their rows stay until its maker's account goes, or each commenter's,
since Skribl tells a host nothing when a drawing is deleted on its own pages.
The chain taken back down deletes the comments on drawings (there is no post
for them to be on).

**Counted, not kept (for now).** Section 3's rule 3 keeps counts as stored
numbers. A comment count that hides what a block hides is each viewer's own,
so it is counted, by the page's own rules, one read a page for each kind
(posts', drawings'); a kept count waits for a measurement that asks for it.
Since the comment thread (section 18) that read is recursive, from the
comments down, each step on the reply's own index, so a reply under one
hidden from the viewer is not counted at any depth.

`harness/verify_socialcomments.py` holds it through the demo's own server
(sections 20 to 28 the drawings'), and `harness/verify_socialposts.py`
sections 10 and 11 the card's ways in; DECISIONS.md ("Comments at /social", and
"Comments on every drawing") says what each check was shown red by.

## 11. Built: notifications

Since the comment thread (section 18), Activity says "replied to your
comment" and "replied with a drawing" where this section says "answered",
and a row's link lands where the comment shows: a comment on its post's or
drawing's page, a reply on the page of what it answers.

From the notifications mock and the owner's "all yes" (Nov 12), A, in the
mock's own classes, sizes and words. `social/activity.py`:

    /activity           who said something on your posts, and who answered
                        you: New, then Earlier, a row each; opening it marks
                        everything seen

**Where it lives.** Signed in, a bell drawn in our pen stands at the top right
of a phone's Home and Explore, where "Sign in" sits before you sign in (44px,
named "Activity"); on a desk, Activity is in the rail after Explore, on every
page, its bell filled and standing in its ring on its own page (a line under its
name before Nov 29). The
bar keeps its four places: Activity is not in it, and on Activity's own page
a phone's top says "Activity" with the way back, as a post's says "Post". The
bell has a dot when something is new since you last looked, and the dot goes
once you look: a tap on the bell lets it fade as Activity opens, and on a
desk's Activity page the rail's fades once the page is there. Since Dec 11
the bell is one shape with a solid clapper (section 98).

**The dot's colour** is a new token for a new job, `--new-dot`: Blooby's
blush a shade deeper on light (`#e64a78`, 3.64:1 on the page, where his own
blush reads 2.58:1, under the 3:1 a mark needs), his blush itself on dark
(`--blooby-blush`, 7.34:1). It is ringed in the page's own ground, so it
stands clear of the bell's line, and each new row in the list wears it too.

**A row** is a comment or an answer, not yours: answering you ("Theo answered
your comment", or with a drawing, "Juno answered with a drawing"), or else on
what you own, a post or a drawing shown outside a post ("Mira said something
on your post", or with a drawing, "Juno commented with a drawing"). Their
face, who and what, when as comments say it ("5m", "2h"), their words under it
in quotes (two lines at most), and the small picture: the drawing they
answered with or drew, else the post's (or the drawing's), cut from its poster
as a draw-back's tile is. Each row is one link to that comment on its page
(`#c-<id>`, a post's or a drawing's).

**Grouped since you last looked.** Several comments on one post since you
last looked are one row, the newest face in front and the next behind, the
newest words under it, and the row opens the newest: "Mira and 2 others said
something on your post" ("Mira and Theo" for two). Answers to you in one
conversation are one row the same way. A drawing keeps a row of its own, so
its picture shows. Earlier keeps a row for each comment, as it was said (the
mock's pictures show the cottage's two comments as two rows).

**Seen is opening Activity.** The page reads the list, then keeps the time it
was opened on your row; the rows that were new keep their dot while you are
there, and next time they sit under Earlier. Nothing to tick or clear.

**Never in it:** yourself; anybody hidden from you (a block either way, or
taken down); a comment taken down, or an answer under a comment you are not
shown; anything on a post or a drawing whose page you cannot see (a block
either way with its maker, it or its maker taken down, a drawing deleted in
the Library or no longer public). A comment deleted or removed takes its row
with it. These are the rules a comment's own page reads (`comments.seen`),
read for many comments at once, so a row always lands on a comment that is
there. The bell's dot reads the same rules, so it never promises a row the
list will not show.

**Landing.** The comment glows a moment in the note's tint, the comment alone
and not the answers under it, then the tint fades over a second and a half
(`comments.js`); nothing moves, so Reduce Motion keeps the fade. One on a
later page of comments is brought in with Load more, a page at a time, and
the page glides to it (under Reduce Motion it is put there). A drawing answer
opened this way draws itself once, sound off, as a post's drawing starts on
its own page, and the post's own waits: the player plays one at a time.
Landing at words, the post's own plays as on any visit. Under Reduce Motion
nothing plays.

**Nothing yet:** Blooby as his Home Screen icon in small, "Nothing new yet",
"When someone says something on your post, or answers you, you’ll see it
here.", and "Make a drawing" ("Make a skribl" until Dec 9), which opens Make's
sheet, as the first visit's button of the same name does.

**Data.** Worked out from the comments, not kept: there is no table of
notifications to keep in step, so a comment deleted, removed or hidden takes
its row with it at once and nothing is ever swept. Two things are kept, on the
site's chain (migration `c276c1445bc1`): `social_people.activity_seen_at`,
when the person last looked (nothing until then: everything is new), and
`social_comments.to_person_id`, whom an answer answers, the author of the
comment or answer whose Answer was pressed. `parent_id` cannot say it: an
answer to an answer sits under the same top-level comment, whoever wrote that,
so without it "answered your comment" would miss every answer to an answer.
Answers already there were filled from the comment they sit under. It is set
to nothing, in code, when that person's account goes (`accounts.delete_person`;
ON DELETE SET NULL is the net). Indexed newest first by whose
(`owner_id, created_at`, which takes the place of the owner's own index) and
by whom (`to_person_id, created_at`): the dot is two searches, one on each,
since you last looked, a handful of rows at most, and Skribl is asked only
when every new one is on a drawing (whether its page is still there). It is
asked once a request, by a page with the bell or the rail. The page reads the
newest 100 comments.

`harness/verify_socialactivity.py` holds it through the demo's own server;
DECISIONS.md ("Activity at /social") says what each check was shown red by.

## 12. Built: likes

From the likes mock and the owner's "I like d." (Nov 13), then "All yes, b":
everyone sees how many, and who liked it is only ever the maker's to see.
`social/likes.py`:

    /p/<id>/like                    POST {liked, at_ms}: your like on a post,
                                    given or taken back
    /b/<skribl_id>/like             the same, on a drawing shown outside a post

**Since Nov 13 the heart is in the row under the drawing** (section 16,
step 2: after the comments, before Share and the ⋯), and Skribl's line has no
lead any more; what follows is the heart as it was first built.

**The heart.** Drawn in our pen, one line round from the notch at the top (the
mock's own path), in a pill at the start of the line under the drawing (the
owner's way 3, "Yes", after "I don't even see the heart to like on many
pages"): on Home's cards, a post's page and a drawing's own page
(`/b/<id>`) alike. It is that line's lead, Skribl's general seam for
one control of a host's (docs/INTEGRATION.md, "A control at the line's
start"), so Skribl dresses it as the loop button at the line's other end:
32px tall, its lilac ground and the line's ink, its hover and focus ring, a
44px tap area from the drawing's edge to 2px under the pill, clear of the
speed's. The scrubber gives it the room (59px with one figure) and nothing
else moves: a card's foot (plays, comments, Share) and a page's
time-and-plays line are as they were. `aria-pressed`, named "Like" or "Liked",
with how many. It stays empty, just its line in the line's ink, until *you*
like it, whatever the number beside it says. The heart and its count are one
part (`_post.html`, `heart()`, and one block of `social.css`, "LIKES"), so its
place can change in one go. Being on the line, it shows when the line does,
and while a drawing can't be shown the line steps away with it.

**Liking.** A tap draws the line round in blush from the notch (about a third
of a second), the blush fills in behind it and the grey line fades under it;
nothing grows, bounces or moves. The same tap takes it back: the blush and its
line fade and the grey line comes back, nothing un-drawing. Under Reduce
Motion it only fades. A count that comes fades in as the pill grows round it,
the scrubber giving up its room as it does and the heart never moving; one
that goes fades first, then the pill closes round the heart (nothing glides
under Reduce Motion). The page changes at once and tells the site; one
request at a time a heart, so quick taps end where the last one left them,
and if the site says no, the heart goes back and the page says why, kindly.

**The liked heart's line** is a new token for a new job, `--heart`, with the
dot's values (`#e64a78` on light, 3.74:1 on a card where Blooby's blush would
read 2.65:1; his blush itself on dark, 6.01:1), his blush inside it; Activity's
small heart wears it. ON THE PILL'S LILAC the line is a step deeper on light,
`--heart-line` (`#d11a32`, the dots' third step: 4.28:1 on a card's pill and
4.17:1 on a page's, where `--heart` would read 2.97:1), his blush itself on
dark (4.89:1 and 6.18:1). The empty heart's line and the count are the line's
ink: 14.27:1 and 13.93:1 on light, 11.43:1 and 14.44:1 on dark.

**How many** is everyone's, in the pill beside the heart, with no number at
zero (just the heart, a 32px circle), counted by the viewer as comment counts
are: a like by anybody hidden from them (a block either way, or taken down) is
neither shown nor counted, anywhere. Home asks once for all its cards (one
grouped read a kind, posts and drawings). One like a person a thing; you may
like your own.

**Who may like:** somebody signed in, not taken down, on a post or a drawing
open to them (the comments' rules, through the same `comments.On`: there for
everybody, no block either way with its maker). Every like shows the site's
token and Origin and is limited a person (120 an hour, likes and taking back
alike). Signed out, the heart is there all the same, and a tap raises a small
sheet: "Like this drawing?", "Sign in, and a tap on the heart lets Mira know
you like it.", Not now and Sign in, which comes back to the same page, where
the heart waits: nothing is pressed for them.

**Each like keeps its moment.** Tapped while the drawing plays, a like keeps
where its replay was, in ms on the drawing's own clock (so the same moment
whether it was watched at ¼× or 16×), read from Skribl's in-post player
through its playhead seam (docs/INTEGRATION.md, "Where the playhead is");
tapped while it is still or paused, no moment, and it counts all the same.
The site keeps only a whole number of ms from 0 to a day.

**The dots on the line** (part 2; the owner's "Just put a smaller dot (same
color as blooby blush) wherever someone likes it. If it doubles someone it
gets redder.", then "All yes, b"). Every like with a moment is a small dot
(5px, phone and desk alike; 6px since Jan 2) over the line under the drawing, in the middle of
the gap between the drawing and the scrubber (on the line itself since it is a quiet one:
182), where *the line itself* puts that
moment: the playhead's own place for it, so a piece played with its long
pauses squeezed lines up as its playhead does, and a Flip's pages each take
their share. Likes that land so close their dots would overlap are one dot of
the same size, a step redder: two together, then three or more, never bigger
and never a number (a desk's longer line can keep apart what a phone's
doubles). On Home's cards and a post's or a drawing's page alike, from the
same grouped read as the count (one for Home's whole page, which holds posts
only), counted by
the viewer in the same way: a like with no moment has no dot, and nobody
hidden from the viewer (a block either way, or taken down) has one. Dots say
where, never who: the page is sent each moment and how many, nothing else.
Your own like moves your dot with your heart: liked while it plays, a dot
fades in where you tapped; taken back, it fades out. Nothing taken down has
dots. They take no taps: a finger on one lands on the line it is on. The
colours are (b), the bell dot's pairing: on light `--heart` (`#e64a78`, the
sheet's dot: same role, same token), then `--heart-2` (`#e33157`) and
`--heart-3` (`#d11a32`); on dark his blush, then `#ff4d78` and `#ff2d5f`;
each 3:1 or more on what is painted behind it (on light 3.64:1, 4.22:1 and
5.24:1 on the page, 3.74:1, 4.34:1 and 5.38:1 on a card; on dark 7.34:1,
6.09:1 and 5.36:1, and 6.01:1, 4.99:1 and 4.39:1). Skribl's player draws
them through its marks seam (docs/INTEGRATION.md, "Marks on the line"); the
site gives the moments and the colours (`--mark`, `--mark-2`, `--mark-3` on
`.post-art`), and never names a part of Skribl's.

**The hearts that rise.** As the replay reaches a dot in normal play (the
player says so: `skribl:mark`), a small heart rises from it about 30px and
fades, gone in a second: it fades in as it starts and never pops, never
grows, and the dot stays. It is the liked heart, 14px, its line the deeper
blush in both themes (`--heart-paper`, `#e64a78`), because the paper it
crosses is the drawing's own, the same in both (3.35:1 on the cream paper,
3.64:1 and 5.20:1 on the page where it starts). A redder dot sends one heart.
Scrubbing, a seek or a jump sends none (the player's rule: only frames of
normal play tell, counted from where play starts; a loop coming round tells
again). CALM AT EVERY SPEED: at most three hearts in the air, each at least a
third of a second after the one before; a dot reached meanwhile sends none,
and nothing waits, so no heart rises late from a dot the playhead has left.
Under Reduce Motion nothing rises: the dot glows a moment (a soft halo of its
own colour fading in and out) and nothing moves. Hearts take no taps: a tap
on the drawing where one is rising pauses it, as ever.

**"Liked by…", the maker's alone.** On their own post's or drawing's page,
under the time-and-plays line: the newest three faces and "Liked by Mira, Ada
and 3 others" (all the names up to three), newest first: the others, never
the maker (the owner's A, Nov 14, "It's not really necessary to say liked by
you because the filled heart" does; until then "you" came first when one was
theirs), and when the maker is the only one, no line at all. It opens the
sheet of who, Make's own sheet in its paper with
the people on one card: each one's face, name, @handle and when, and under
when the moment their heart landed ("0:06") where one was kept, newest first,
each a way to their page, the maker's own among them, and "Only you can see
who liked it." Past 200 the site's own Load more brings the rest, a page at a
time (the outside review's B04, Dec 17). Nobody else is sent any of it. The maker's own like, given or
taken back, brings the rows up to date at once; the line comes or goes only
when somebody else's like came or went meanwhile, its room opening or
closing.

**In Activity** a like is a row like a comment's, its face wearing a small
liked heart: "Mira liked your post", when, and the post's small picture.
Several since you last looked on one post are one row, the newest face in
front ("Mira and 4 others liked your post"); a like says no words, so under
Earlier likes stay one row a post as well. A like row opens the post at
"Liked by…" (`#liked`), which glows a moment in the note's tint and fades, as
a landed comment does; with no line there (the other like gone since, its
maker the only one), it lands on the post's heart. **Likes never light the bell's dot:** a like needs no
answer, so it waits under New, with its own dot. You never see yourself;
nobody hidden is in a row. Activity's line says "Who liked your posts or said
something on them, and who answered you.", and with nothing yet, "When
someone likes your post, says something on it, or answers you, you’ll see it
here."

**Deleting is real, and said in code:** a post goes with its likes
(`posts.drop_post`), a drawing deleted through the site with its likes
(`posts.bloob_delete`), an account with its own likes and every like on what
it made (`accounts.delete_person`). The ON DELETE CASCADEs are the net. The
Privacy page and docs/LAWYER-NOTE.md say likes are kept: who liked what,
when, and where in the replay.

**Data.** One table on the site's chain (migration `a81c5c4dde3a`, after
`c276c1445bc1`), `social_likes`, shaped as `social_comments` is: on a post
(`post_id`) or a drawing (`drawing_id`, its skribl's public id), exactly one
(`ck_social_likes_on_one`); `owner_id` (whose it is), `person_id` (who),
`at_ms` (the moment, or nothing) and `created_at`. Unique on (person, post)
and on (person, drawing); indexed by the thing and when (a thing's count, and
who liked it, newest first) and by whose and when (Activity, since you last
looked and before, each one search).

**Pad and Flip:** the seams are shared. `player.playhead()` is one read-only
method on the in-post player that plays Pad drawings and Flips alike, so a
like on a Flip keeps its moment the same way; the line's lead is one slot in
that player's line, which a Flip's post wears as a drawing's does, so the
heart sits on both the same; and the line's marks are that player's too, so a
Flip's likes are dots on its line and send up hearts as a drawing's do (a
Flip's dots wait for its pages, which say where its moments are and come
with the drawing on the first tap). Nothing changes in either editor.

`harness/verify_sociallikes.py` holds it through the demo's own server;
`verify_inline.py` and `verify_seam.py` hold the seams. DECISIONS.md ("Likes
at /social", parts 1 and 2) says what each check was shown red by.

## 13. Built: follows

From the follow mock and the owner's "Yes to all" (Nov 13): B, yours alone.
Who follows whom is only ever the person's own to see; nobody has a count on
show. `social/follows.py`:

    /@<handle>/follow           POST {following}: follow them, or stop (a yes
                                or a no, never "toggle")
    /home/show                  POST {show}: what Home opens on, "following"
                                or "everyone", kept for the account

**The button.** First in the row on somebody's page, before Share and ⋯ (on a
desk the same row, beside their face): Follow, the action's purple with a
plus drawn in our pen, 44px. A tap makes it Following at once, the quiet
button, its check drawing itself in the pen; nothing moves, the purple fades
and the words cross over, and under Reduce Motion it only fades. Both words
sit in one place inside it (one grid cell), so it is as wide as "Following" in
any font and Share and ⋯ never move. It is named "Follow Theo Lind", then
"Following Theo Lind", and says so to a screen reader. Never on your own
page, nor on somebody you blocked (Unblock is there), and never on a card:
the name on a card already opens the person's page. No "Follows you". (Since
Nov 28, the owner's "all yes" to Talking, mocked: when they follow you, the
button says **Follow back**, named "Follow back Theo Lind", on their page and
on your Followers list, so you can see who you could write to; letters go
between two who follow each other. Nothing else says it. verify_socialfollow
15.)

**Unfollowing asks once.** A tap on Following raises a small sheet, Make's
own: "Unfollow Theo?", "You'll still see Theo's posts under Everyone.
They aren't told.", Keep following beside Unfollow, the big button, the
focus on Keep following. Nobody is told either way.

**Yours alone.** On somebody else's page there is only Follow or Following:
no line, no count, no list, not in the page and not in its source. Your own
page says who under its buttons, the twin of "Liked by…": "Followed by Mira,
Theo and 2 others" with their drawn faces (every name up to three, else two
and how many more, newest first), or before anybody follows you "You follow
Mira and Juno"; with nobody either way there is no line, so nothing ever says
zero. The line opens Make's own sheet in its paper with the one pill,
Followers | Following, each list newest first with when (in your own time),
the people on one card, each a way to their page, and
"Only you can see who follows you, and who you follow." Each row wears the
Follow button their page wears (the owner's "A", Nov 15): Following on whom
you follow, a tap asking "Unfollow Theo?" over the lists, and the row staying
with Follow on it, so a slip is one tap back; Follow on a follower you don't
follow back. The when sits after the @handle; your page's counts change with
the tap, your own, never theirs. Both lists sit in one
place in the sheet, so it keeps its height as the pill moves between them. It
lists the newest 200 of each, and past 200 the site's own Load more brings the
rest, a page at a time (the outside review's B04, Dec 17: the rest had
dropped off without a word); the line's count is exact. Opened at
`#followers` or `#following` (a follow row in Activity), the sheet rises on
that list.

**Counted by the viewer**, as likes are: anybody hidden from you (a block
either way, or taken down) is in no line, no count and no list, and in
nobody's Following.

**Who may follow:** somebody signed in and not taken down, anybody else who
is there for them (not taken down, no block either way), never themselves;
the token and Origin first, then the limit (60 an hour, follows and unfollows
alike). A refusal in the page puts the button back and says why, kindly.
Signed out, Follow is there all the same, and a tap raises the small sheet the
heart uses: "Follow Theo?", "Sign in, and Theo's new posts show first on
your Home.", Not now and Sign in, which comes back to the same page, where
Follow waits: nothing is pressed for them.

**Home's pill, Following | Everyone**, under the composer, the Gallery's New /
Hot value for value (the same control, the same glide; the site names its own
tokens for the Gallery's values, `--pill-on-fill`, `--pill-on-ink` and
`--pill-off-ink`). Home opens on Following once you follow somebody, on
Everyone before that, and on your own pick once you make one: a tap keeps it
for the account (`social_people.home_feed`), so it holds on every device. The
switch: the pill glides, the posts fade, change while they can't be seen, and
fade back; the page doesn't scroll. Under Reduce Motion the pill is put there
and the posts only fade.

**Following never runs out.** It is the people you follow and you, their
posts (posts only, as all of Home since the map's step 3; until then their
drawings shown outside a post too, through Skribl's listing's `authors`:
docs/INTEGRATION.md), newest first, nothing ranked. After the last of them,
a small tick and "You're caught up with the people you follow." (now and then
it is Blooby, on his own line: section 170), then Fresh from everyone: everybody else's, so nothing shows twice. Load more
carries on through both (a cursor of Following's own says which part it is
in). Somebody who follows nobody and is on Following gets a kind card, "You're
not following anyone yet", how, and Look around (Explore), then everyone's.

**In Activity** a follow is a row like a like's, its face wearing a small
Follow (the action's purple, a white plus in the pen), and no picture: "Mira
followed you"; several since you last looked one row, the newest face in
front ("Mira and 2 others followed you", "Mira and Theo followed you"). One
person opens their page; several open who follows you. Under Earlier a day's
follows stay one row: those within a day of the newest of them (the site
keeps no time zone of yours, so a day is 24 hours, not a date). **Follows
never light the bell's dot:** a follow needs no answer. **Following again
never tells them twice:** an unfollow keeps the row with the time it ended,
so following again keeps the first time, and Activity, which reads it, has
nothing new to say; a follow taken back has no row. Activity's line says "Who
followed you, liked your posts or said something on them, and who answered
you.", and with nothing yet, "When someone follows you, likes your post, says
something on it, or answers you, you'll see it here."

**Blocks:** a block ends a follow both ways, and for good (the rows go), and
none can begin while it stands; lifting the block brings none back. Somebody
taken down drops out of every list and every Following.

**Deleting is real, and said in code:** an account goes with its follows both
ways (`accounts.delete_person`, through `follows.drop_person_follows`); the ON
DELETE CASCADEs are the net. The Privacy page and docs/LAWYER-NOTE.md say
follows are kept: who you follow and since when, and that you once did after
an unfollow.

**Data.** One table on the site's chain (migration `1757a4385be8`, after
`a81c5c4dde3a`), `social_follows`: `follower_id`, `followed_id` (both to
`social_people`, ON DELETE CASCADE), `created_at` (when they first followed),
`ended_at` (when they unfollowed, or nothing while they follow); unique on the
pair, never yourself (`ck_social_follows_not_self`); indexed both ways newest
first, by `(follower_id, created_at)` and `(followed_id, created_at)`. And
`social_people.home_feed`, Home's pick. Home's Following is one read of posts
(the people you follow as a subquery, on the posts' own person index: SQLite
plans it as a MULTI-INDEX OR), as Everyone's page reads them, with no read a
card (and until the map's step 3 one of drawings).

**Pad and Flip:** nothing changes in either editor. Home's cards play Pad
drawings and Flips in the one player they share, so Following shows both
alike; the one change on Skribl's side is the listing's general `authors`,
which any host may use for a feed of the people somebody follows.

`harness/verify_socialfollow.py` holds it through the demo's own server;
`verify_createpost.py` holds the listing's `authors`. DECISIONS.md
("Following at /social") says what each check was shown red by.

## 14. Built: Settings and the theme

From the Settings mock and the owner's "Yes to all" (Nov 13), asked after
"where is the theme picker and other settings?": one choice for Blooby, the
Pad and Flip, and Settings easier to find.

**The Theme row, first on Settings** (`/you`; since section 166 the first card
of a list), its own small card (86px, so the places' rows sit 98px lower): the Pad's own settings row, in its
words and order, **Theme**, then **System**, **Dark**, **Light**, System
keeping the Pad's tip, "Follow the device's appearance setting", and "For
Blooby, Pad and Flip" under the row's name, so the one-choice part is said
once, where it matters. The switch is the Pad's: 216 x 52, three 44px
choices in equal thirds, 15px words at one weight, the one pill sliding under
the choice in the Pad's 0.26s. Its track is the second button's dress (the
site's control on a card); the pill and its inks are the site's one pill
(`--pill-on-fill`, `--pill-on-ink`, `--pill-off-ink`, the Gallery's values, as
Home's pill wears them). Nothing is pressed in the page as sent: the choice
lives in the browser, and `you.js` presses it as the page starts, the pill
fading in where it belongs (never sliding in).

**One choice, Skribl's own.** Blooby, the Pad and Flip live at one address, so
they keep one choice: Skribl's, under `skribl_theme_v1`. The site reads and
sets it only through Skribl's own theme code, the documented seam
(docs/INTEGRATION.md, "Skribl's theme on your pages"): every page includes
Skribl's head boot (`skribl/_skribl_theme_boot.html`, inline in `<head>`,
before the first paint, by the page's own nonce, the one inline script the
site's policy allows) and loads `lib/theme.js`; the row calls
`SkriblTheme.set()`. Pick Dark on Settings and the Pad opens dark, its switch
saying Dark; pick Light in the Pad's menu and Blooby is light when you come
back, its row saying Light. Another tab follows, and so does a page the back
button brings back whole (`social.js`, on `pageshow`). Skribl knows nothing
about the site. The one change in Skribl, for every host: **the boot says dark
out loud** (`data-theme="dark"`), where dark used to be the attribute left
off, so `social.css` can tell light, dark and nothing stamped apart. Light
chosen is the light ramp; dark chosen is the dark ramp; nothing stamped (no
script ran) follows the device, so the dark ramp is written twice, once for
each way to dark, and `verify_socialsettings` holds the two copies to the
same words. **The browser's bar** follows the choice too: both of the site's
theme-color metas (one for a light device, one for a dark) carry both
grounds, and Skribl's boot says the chosen one in each.

**The switch is kind.** A tap cross-fades the whole page into the chosen theme
in the site's own 0.28 seconds (a same-page view transition, the way a page
change already fades) while the pill slides there; under Reduce Motion the
page still fades and the pill is put there. A tap made while the page fades
(it lands on the page itself then) is kept, and its fade waits for the first
to end, so the page never jumps from half way. Never a flash: the next page
opens in the chosen theme from its first frame, because the boot stamps it
before anything paints. A browser without view transitions changes at once.

**Finding Settings.** (a) The gear says **Settings**: at the top right of your
own profile on a phone, in the Share button's dress (112 x 44 in this box's
font), and in your row of buttons on a desk, Edit profile, your face, Share,
then Settings (125 x 44). Nothing moves for it. (b) On a desk, **Settings in
the rail**, above your name at its foot, on every page (215 x 52), lit like
Home on Settings and the pages it leads to (Invites, deleting the account),
where You stays lit too, as the mock's picture has it. A phone's bar keeps its
four places, as it did for Activity. Not (c), a Settings row on your profile:
it would sit above your drawings.

**Signed out: nothing new.** No switch, no Settings: System follows the
device, and the Pad's and Flip's own switch (open to everyone through Make)
sets the one choice, so picking Dark there makes Blooby dark too.

**No other settings now.** The mock's list of what could come later (the
speed a drawing plays at, sound on, playing a post's drawing by itself, Tips
and Help cards, the bell, who can say something on your posts, taking your
drawings with you) waits for the owner to pick any.

**Pad and Flip:** nothing visible changes in either editor. Their switch
stays exactly as it is and now sets Blooby too; the one change is in
Skribl's head boot, which both share, and in `lib/theme.js`, which both load:
dark said out loud, which their stylesheets do not read.

`harness/verify_socialsettings.py` holds it through the demo's own server;
`verify_theme.py` holds the boot for any host. DECISIONS.md ("Settings: the
theme, one choice for Blooby, Pad and Flip") says what each check was shown
red by.

## 15. Built: mutes

From the mute mock and the owner's "Yes to all" (Nov 13): C, quiet
everywhere, and rule 3, mute and follow kept apart. Mute is a break from
somebody, not a wall: what comes to you goes quiet, and what you go to stays.
`social/mutes.py`:

    /@<handle>/mute             POST: mute them (JSON: {ok, muted, following})
    /@<handle>/unmute           POST: unmute them (JSON from the ⋯, the
                                toast's Undo or the line on their page; a
                                form from Settings, which comes back to it)

**Where.** "Mute @theo" in the ⋯ on somebody's page, first, the gentlest, and
on their posts and drawings after Copy link and Share…, before Report and
Block, so the two danger rows stay together; under it, what it does: "Their
posts, comments and likes stop reaching you. They aren't told." Its icon is
a closed eye drawn in our pen, never a speaker (a drawing's own sound switch
is the speaker). The row is the sheet's own (17px at 600, its words starting
where Report's and Block's do, its eye centred on the other icons), with a
second line as Make's doors have. Signed in alone; never on your own; muted,
it says "Unmute @theo" and "Everything comes back, just as it was."

**Nothing is asked first.** The tap mutes. The sheet goes down; on Home every
card of theirs folds away from where you are (it fades, then its room closes
and the next post rises into its place); on their page a line opens under
the buttons; a post's own page stays as it is, since you went there. Once the
sheet has gone and the site has said yes, a toast rises: "Theo is muted.
They aren't told." with Undo, for seven seconds, the Pad's own time for an
Undo; on a phone 12px above the bar, on a desk at the foot of the page in the
middle of the column, clear of the rail. Only Undo takes a tap: a tap on its
words reaches the page under it. Undo brings everything back the same way and
says "Unmuted. Theo's posts are back." A refusal puts everything back and the
toast says why. Under Reduce Motion nothing glides: a room is put there or
away only while what it holds can't be seen, and the fades remain.

**What goes quiet** (C), for you alone:
- Home, Following and Everyone: their posts, left out in the query, so every
  page stays whole (Home holds posts only since the map's step 3);
- Explore, and Skribl's other listings of everybody's: their drawings,
  through the feed filter the host installs (below);
- comments, on what you read and on your own: their comment or answer is one
  quiet line in its place, in Activity's own voice: "Someone you muted said
  something. Show" ("… answered." for an answer), the eye where their face
  was. The whole line is the button; Show opens it for that visit (the line
  fades, the room opens, the comment fades in). The comment is hidden for
  real while folded (no tap or screen reader reaches its Answer or ⋯), and
  the answers under it, by others, stay as they are;
- Activity: their comments, answers, likes and follows leave it and never
  light the bell's dot; a group they were in says the rest ("Juno and Mira
  liked your post"). Nothing is deleted: Activity is worked out each time, so
  unmute them and every row is back.

**What stays.** Their page, which says "You muted Theo · Unmute" under the
buttons to you alone (to them and to everybody else their page is exactly as
it was, in its source too); their posts and their drawings' pages, their
Gallery on their page, a drawing's link page and its payload. The
visibility policy is untouched: a mute never hides a page.

**Counts and "Liked by…" stay true,** for everybody and for you: a folded
comment is counted, their like is in the count and in "Liked by…", their
follow in "Followed by…" (since the map's step 5, in the counts and the
lists).

**Rule 3: mute and follow stay apart.** Muting never unfollows (so nothing
changes on their side, not even their own list of who follows them), and
unfollowing never unmutes. Following them, the toast says "Theo is muted.
You still follow them." Their posts stay out of Home, Following too, until
you unmute; to unfollow, tap Following, as always.

**Settings** lists Muted just above Blocked, in the Blocked panel's own rows,
newest first: their face, name, @handle and Unmute; "You see less of them.
They aren't told, and nothing changes for them."; with nobody, "Nobody. If you
mute someone, they're listed here, and you can unmute them." Nobody a block
either way or a takedown hides is listed: somebody you muted and then blocked
is under Blocked, and back under Muted, still muted, once unblocked.

**Who may mute:** somebody signed in; anybody who is there for them (not taken
down, no block either way), never themselves; the token and Origin first,
then the limit (60 an hour, mutes and unmutes alike). Unmuting lifts your own
row, whoever it named. A mute is private: nothing on their side changes, and
they aren't told. Later, not now: muting words and tags, a mute for a while,
muting from an Activity row.

**A mute reaches Skribl's listings** through the feed filter the host
installs, which Skribl now tells which listing it is (docs/INTEGRATION.md, "A
filter can ask which listing it is"): a filter that names `author` is told the
one author a listing is narrowed to, or `None` for many people's. The host
leaves out `social.muted_authors(viewer_id)` only when it is `None` (the demo's
`app.py` does), so a mute quiets Skribl's listings of everybody's (the first
visit's gallery, Skribl's own /gallery) and keeps their page's Gallery and More
from. The visibility policy never hears of mutes.

**Data.** One table on the site's chain (migration `4cdc4af46a77`, after
`1757a4385be8`), `social_mutes`: `muter_id`, `muted_id` (both to
`social_people`, ON DELETE CASCADE), `created_at`; unique on the pair, never
yourself (`ck_social_mutes_not_self`); indexed by whose newest first
(`muter_id, created_at`: Settings) and by whom (`muted_id`: deleting an
account). Unmuting deletes the row. Whom you muted is one read a request, by
your public id and the pair's index, shared by the site's pages and the
host's filter, so Home reads it once whatever it shows. **Deleting is real:**
an account goes with its mutes both ways, in code
(`accounts.delete_person`, through `mutes.drop_person_mutes`); the CASCADEs
are the net. Privacy and docs/LAWYER-NOTE.md say mutes are kept, who and
since when.

**Pad and Flip:** nothing changes in either editor. Mute goes by who made a
post, so a muted person's Flips leave Home as their drawings do, and the
in-post player that Pad drawings and Flips share is untouched. The one change
on Skribl's side is the feed filter being told a listing's `author`, which is
no editor's.

`harness/verify_socialmute.py` holds it through the demo's own server;
`verify_hostseams.py` and `verify_createpost.py` hold the feed filter's
`author`. DECISIONS.md ("Mute at /social: quiet everywhere") says what each
check was shown red by.

---

## 16. The map: a post is the one thing people share

The owner, Nov 13, after Explore's card turned out to be a different card
from Home's: "I'm starting to think we should do the social site like
skribls.net. It's a social site already that we were going to drop skribl
into as a feature, like GIF, add image, add video, poll... we can have the
gallery which is just the skribls (not post) and library drafts as part of
profile? We are kind of getting disorganized and random. We can clean this
up." Then, to the map below and its defaults: "Yes on everything." And
after it: "Also gallery of everyone is a thing, then can select followers,
everyone, and more filters to come down the road."

**Why.** The original intent (docs/SKRIBLS-NET.md) was Skribl as a feature
of a social site: a drawing rides in a post the way a video does, beside the
photos, video, emoji, GIF and polls skribls.net's composer already has.
Section 1's three layers still say so. What drifted was the site's side: it
came to treat a post and a drawing shown outside a post as two kinds of
thing. Home held both, Explore borrowed Skribl's Gallery (its own card, its
own initials for faces, no heart and no comments), a profile's Skribls was
the Gallery too, and likes and comments each had two routes, one for a post
and one for a drawing outside a post. Two cards on the same site was the
first thing the owner saw of it.

**The map.**

| Place | What it is |
|---|---|
| **A post** | The one thing people share: words, and one thing attached, a drawing or a Flip (words optional). Likes, comments, Activity, mutes and reports are about posts. |
| **Home** | Posts: Following, or Everyone. |
| **Explore: the Gallery of everyone** | Drawings and Flips as drawings, each opening its post: Following, or Everyone, with more filters to come. Home's Everyone already shows everyone's posts, so Explore shows the drawings. Since Nov 14 every drawing and Flip the site's people shared, in a post or not (below, "The Gallery is every skribl"). |
| **A profile** | Posts · Gallery · Likes · Drafts (and Bookmarks between Likes and Drafts since part two: section 17). **Gallery** is the same Gallery with one person in it: every drawing and Flip they have shared, as drawings, each opening its post. **Likes** and **Drafts** are yours alone, on your own profile; Drafts are the drafts Skribl already keeps on your account (SkriblDraft). |
| **Make** | One composer, the same from the bar and from Home: words, and Draw or Flip. Built Nov 14 (section 17, "The composer is built"), with Yours beside Draw and Flip. |
| **Activity, Settings** | As built. Settings from the ☰ on a phone (and the profile's button), the rail on a desk. |

**The owner's decisions (Nov 13, "Yes on everything").**

1. **Every share is a post** (words optional). Your Gallery collects every
   drawing you have shared, each opening its post. This replaces the Nov 11
   A, "Home holds every drawing, posts or not".
2. **Drawings already shared without a post stay in their author's Gallery**,
   so nothing is lost: the Gallery shows them, and Home shows posts from
   then on.
3. **Photos, GIFs, video and polls: not now.** The composer keeps room for
   them in the same place a drawing goes. skribls.net has them already. A poll
   would be the easy first one. Photos and video bring storage that grows
   with use (a bill: asked first, WORKING-AGREEMENTS "Spending") and a
   child-safety duty to scan and report; a GIF needs an outside service. Each
   comes with its own plan and the owner's yes.
4. **The look, from the quick-patterns mock**
   (https://claude.ai/artifact/S7171kFpfXxiLUzPLJJYwY, its defaults):
   - **One calm card for every post** (its B): at rest, who made it, the words,
     the drawing with its play button saying "drawn in 5 sec" (as Explore's
     does today), and one row. Press play and the drawing's line (scrubbing,
     speed, loop, the likes' dots) glides open under it and stays. A post's
     own page shows the line from the start. Faces are the site's: the
     empty circle before somebody draws one, never an initial. (CHANGED
     Nov 19, the owner's "all yes" to the walkthrough's mocks, choice 9,
     with today's circle beside it: a face not drawn yet shows its initial
     on a card, a post's own page and Activity, as a comment's has since
     Nov 17. A Gallery tile's small face is still plain. Section 21.)
   - **One row under every card** (its B): 💬 count, ♡ count, Share, ⋯, and
     Open › at the end (taken off Nov 19, the owner's "completely remove
     open": a tap on a card opens it; DECISIONS.md, "Draw back, mocked").
     The heart moves into the row from the drawing's line
     (the line keeps the likes' dots, and the hearts still rise from them);
     the ⋯ moves from the head into the row; the plays sit beside the time,
     and nothing is said at none.
   - **A profile's tabs** in the pen's underline, as the bar marks the page
     you are on (its B), now Posts · Gallery · Likes · Drafts. The Gallery and
     Drafts tabs are mocked before they are built.
   - **A ☰ on a phone** at the top left of Home and Explore, opening the
     site's own sheet: Settings, Community rules, Privacy, Your reports, Sign
     out. Help joins it when there is a Help page. The profile keeps its
     Settings button; a desk is unchanged.
   - **Make stays in the bar.** A floating button would sit over every card's
     Share.
   - **You stays your face with the word "You".**
   - **Counts on every profile** (its A): "3 followers · 2 following", "New
     here" while nobody follows them yet, a following count only when it is
     not zero. The lists of who follows whom stay yours alone, opened by the
     counts on your own page, where they take the place of "Followed by…".
     This replaces the earlier Nov 13 B, "no counts, ever".
5. **The Gallery of everyone** (the owner's addition, the same evening):
   Explore becomes it, with Following | Everyone, and more filters later.
   Mocked (https://claude.ai/artifact/LXxXHjTX9JwjK4kGYL8Vuy) and answered,
   the owner: "Your picks are great": the tiles are B, DRAWINGS FIRST, a grid
   of the drawings themselves, two across on a phone and three on a desk,
   each the drawing on its paper with a small "▶ 15 sec" (a Flip's pages),
   the maker's face and first name under it (their whole name since Nov 14,
   "Your picks"), and the hearts and comments
   only when there are some; THE BAR SAYS "GALLERY", Blooby's Explore icon
   kept; A TAP OPENS THE POST, where it plays with its line from the start;
   FOLLOWING | EVERYONE on top (Home's own pill), New, Hot and search under it
   as today. A profile's Gallery tab is this grid with one person in it.

**What stays.** The three layers (section 1). Section 8's item 9: our own
build, not a copy of skribls.net; it is skribls.net's shape that is taken.
Skribl's own pages, its /gallery, and every seam a host uses, so Skribl can
still stand alone and still drop into skribls.net. Nothing changes in the Pad
or Flip. On Skribl's side one new option on the in-post player, a seam: a
post's line can wait until it is played (the site turns it on; Skribl's own
pages and other hosts stay as they are).

**What goes, as it is built.** Drawings outside a post in Home;
the likes and comments of a drawing outside a post (`/b/<id>/like`,
`/b/<id>/comments`), the few there are kept readable, nothing deleted; Home's
drawing card (`data-kind="s"`). Each goes in the PR that replaces it, with the
suites that held it. The first and the last went with step 3 (DECISIONS,
"Home shows posts only"). The likes and comments STAY (the owner, Nov 14,
"Keep likes and comments", once the Gallery held every skribl): a drawing
shown outside a post keeps its own, by section 17's rule, one drawing, one
conversation.

**The order**, one PR at a time, each finished before the next starts:

1. This map (docs).
2. The one card and its row, on Home and a post's page.
3. Every share is a post; Explore becomes the Gallery of everyone,
   Following | Everyone (its tiles mocked first).
4. A profile's tabs: Posts · Gallery · Likes · Drafts (the Gallery and
   Drafts tabs mocked first, with step 3's tiles).
5. The ☰ on a phone, and the counts.
6. Likes and comments on posts only; what goes, taken out. (Changed, Nov
   14: they stay on a drawing shown outside a post, and one drawing has one
   conversation; section 17.)
7. Add to Home Screen (the owner, Nov 13, after the map): a way to put
   Blooby on a phone's Home Screen, so it opens full screen like an app.
   Mocked first, once steps 3 to 6 are in. Built Nov 15 (below, "Add to
   Home Screen is built"). (The owner also noted that in
   Bluesky a speech bubble with dots means direct messages: our 💬 is the
   plain bubble, as Bluesky's replies are, and stays so.)

**Step 2 is built** (#892; DECISIONS, "The one card: calm at rest, and one
row"): the row under every card, the line that waits (`line_waits`), the
heart in the row and the post page's one ⋯. The notes written for it
before it was built are in this file's history.

**Step 3's first part is built** (DECISIONS, "Explore becomes the Gallery
of everyone"): Explore lists the site's own posts as their drawings
(`social/gallery.py`: the page at `/explore`, and a page of its tiles
at `/explore/more`, JSON, for Load more and a new pick), the tiles the
mock's B, Following | Everyone on top,
New, Hot and search under it, and the bar says Gallery. Its Hot is Skribl's
new seam, `recent_plays()` (docs/INTEGRATION.md, "What is played most, among
your own posts").

**Step 3 is built**, its second part too (DECISIONS, "Home shows posts
only"): Home's feed, Following and Everyone, signed in and out, holds posts
alone (`posts.feed_page`; one person's, More from, kept their drawings until
More from went, Nov 20). A
drawing shown in the gallery outside a post, the Pad's own or anything
shared before posts, is on no Home and was not in the Gallery of everyone
(it is since Nov 14: "The Gallery is every skribl", below); it keeps its own
page (`/b/<id>`), its maker's page (their Skribls then, their Gallery
since step 4) and More from, so nothing is lost. The first
visit is as it was: Skribl's own Gallery section, every public skribl (until
the small yeses after step 4, below). Next is step 4.

**Step 5 is built** (DECISIONS, "The ☰ on a phone, and the counts"),
before step 4 (a profile's tabs), built since. The ☰, drawn in our pen, sits at the
top left of a phone's Home and Gallery and opens the site's own sheet, the
⋯'s (`_menu.html`): Settings, Community rules, Privacy, Your reports (an
admin's alone: the page is nobody else's) and Sign out; signed out, the
same ☰ holds Sign in, Community rules and Privacy. A desk is unchanged.
Every profile says its counts under the @handle (`follows.counts`, counted
by whoever looks, as a like's count is): "3 followers · 2 following", "New
here" while nobody follows them yet, a following count only when it isn't
zero. On your own page the counts open your lists and took the place of
"Followed by…"; on anybody else's they are words, and the lists stay yours
alone. Where section 13 says nobody has a count on show, this is the
decision.

**Step 4 is built** (DECISIONS, "A profile's tabs"): where a profile's
Skribls heading and Skribl's Gallery section were, Posts · Gallery · Likes ·
Drafts on your own page and Posts · Gallery on anybody else's, Posts first,
the chosen tab marked with the bar's own pen line (since Nov 29 the owner's
flourish, since Dec 23 the tongue, section 151); each tab a link with its
own address (`/@<handle>`, then `/gallery`, `/likes`, `/drafts`), the
back button and a shared link landing on it, the line drawing itself under
each (since Nov 14; it glided at first) and the panel fading between them
(`profiles.py`, `_profile.html`, `tabs.js`). Posts and
Likes are Home's one card; the Gallery is the Gallery of everyone's tile
with one person in it, a drawing shown outside a post opening its own page,
so nothing is lost; Likes and Drafts are yours alone, nothing of either on
anybody else's page or in its source. Drafts are the ones Skribl keeps on
your account, listed through its new seam `list_drafts()` and opened in the
Pad or Flip with `?draft=<id>` (docs/INTEGRATION.md, "A person's drafts on
your own page"). SINCE NOV 19 A TAP ON A DRAFT'S TILE OPENS IT INSIDE A POST
(the owner's "All yes" to the walk of Save and Drafts: that link left the
site for the editor by itself, with no way back): the composer's sheet with
the editor over it, as "Use one you made" opens one, the sheet unseen until
Add; the link is still the tile's own, for a new tab (`compose.js`,
`SocialComposer.draft`; `verify_socialprofile` 20). Next was step 6, which
the owner changed (section 17).

    /@<handle>                   Posts, which opens first
    /@<handle>/gallery           the Gallery
    /@<handle>/likes             Likes, yours alone (anybody else: the page)
    /@<handle>/drafts            Drafts, yours alone (anybody else: the page)
    /@<handle>/more              a tab's first page or its next, ?tab= and
                                 ?before= (JSON {html, next, tab})

**Six small yeses after step 4** (the owner, Nov 14; DECISIONS, "Six small
yeses"). A TILE WEARS ITS DRAWING'S OWN GROUND: the box around a drawing whose
shape is not the tile's is the colour the drawing is painted on, the Pad's
dark for a drawing made on it, never cream bars; the paper where it is not
known; Skribl's `describe_posts` says it (`ground`, a hex colour or nothing:
docs/INTEGRATION.md), in the Gallery and a profile's Gallery tab (and on a
draw-back's tile, since More from went, Nov 20).
A TILE SAYS THE NAME AS WRITTEN ("Mr. Blood"), cut with … only when it does
not fit. THE FIRST VISIT (Home signed out) keeps its welcome, and under
"Fresh from everyone" the Gallery of everyone's six newest (posts only then;
every skribl since, below), then
"See the whole Gallery ›", where Skribl's own Gallery section was; with
nothing shared, the Gallery's own words. "LIKED BY" LEAVES THE MAKER OUT
(above, section 12). NO "MAKE YOUR OWN" ON A POST'S PAGE: Make stays in the
bar and the rail. DELETING A POST FROM YOUR OWN PAGE keeps you there, the
post folding away where it was; from a post's own page it still lands on
Home with its note. And the answer to step 4's question: a mute does not
take that person's posts out of your Likes, which are your own record of
what you did.

**The Gallery is every skribl, and the eye** (the owner, Nov 14; DECISIONS,
"The Gallery of every skribl"). To the Gallery as built, posts only: "I
thought gallery was only skribls (pad or flip)?", then "Yes, your picks".
This changes the map's word for the Gallery, and for the Gallery only:
Home stays posts. THE GALLERY OF EVERYONE (Following and Everyone, New and
Hot, a search), THE FIRST VISIT'S SIX and A PROFILE'S GALLERY hold every
Pad drawing and Flip the site's people shared, in a post or not: a post's
drawing opens its post, one shown outside a post its own page
(`/b/<id>`), with its length, its maker's face and whole name, and its
hearts and comments when there are some. Never a face, a comment's drawing,
one kept link-only, or one by somebody not on the site (Skribl's own /gallery
keeps those). New and Hot hold both kinds in one order, Load more walks both
by one cursor, and the search reads a post's words, a drawing's title, and
the maker's name and @handle: two reads a page long, the site's posts and
the rest through Skribl's new seam `shared_skribls()` (docs/INTEGRATION.md,
"Your people's drawings beside your own posts"), merged in one order.
THE EYE, on your own Gallery tab alone ("Yes, the eye in view"; "The stage
is too much to show, but there should be a gallery toggle in profile
library"): each of your tiles wears a small eye at its top right; one tap
hides the drawing from the Gallery (the eye crossed, "Hidden", the drawing
faded, the site's toast "Hidden from the Gallery" with Undo), tapped again it
is back. A post's drawing by the site's own flag on the post
(`social_posts.gallery_hidden_at`): the post stays on Home, in your Posts and
everywhere a post is. One shown outside a post by its visibility in Skribl,
public ("In the gallery") or link-only, as the Library's own switch changes
it; your link-only ones are on your own Gallery tab, hidden, and their page is
yours alone. Nobody else sees the eye, in the page or its source. AND A POST
DELETED FROM YOUR OWN PAGE says so in the same toast, near the finger ("Yes",
the answer to the six small yeses' question): "Your post is gone, its drawing
with it.", no Undo, a delete is final. The toast never covers a button
someone is pressing fast: where an eye, or the next card's ⋯, would be under
it, it rises just above them.

    /p/<id>/gallery                 your post's drawing in the Gallery, or not
                                    ({"gallery": true|false}, JSON)
    /b/<skribl_id>/gallery          your drawing shown outside a post, the same

**A drawing on a photo keeps its photo at its sides** (the owner, Nov 14,
"Yes to both, build them"; DECISIONS, "A drawing on a photo keeps its photo
at its sides"). Asked on their phone, on a profile's Gallery tab: "will the
player not show the strips on the side?" A TILE OF A DRAWING MADE ON A
PHOTO shows that photo at its
sides: a second copy of the drawing's plate behind it (`_gallery.html`
`plate_fill`), scaled to cover the box a quarter over, blurred 16px, a little
more saturated and at 0.9, so a photo is never framed in cream or dark bars.
A drawing on a plain ground keeps its strips in its own ground, as before: on
a line drawing the blur is a coloured haze. The ▶ and, on your own Gallery
tab, the eye stay on top of every tile (the copy comes first in the box and
nothing has a z-index; the first mock lifted the drawing over the ▶ and the
owner saw it). Every tile that frames a plate: the Gallery, a profile's
Gallery tab and the first visit's six (and More from, until Nov 20). Hidden with the eye, the
picture at its sides fades with the drawing. Skribl says which drawings are
on a photo (`describe_posts` `on_photo`), from a column written at post
time beside the ground's (docs/INTEGRATION.md, "The ground a drawing is
painted on"). Until Jan 1 that counted the canvas a take began on, which every
take kept, blank or not, so a plain tall drawing had the haze after all: the
next play of one from before then puts it right; a drawing from before the columns is read from the drawing
until `python -m skribl.backfill_ground --write` is run, which is optional:
nothing breaks without it.

**A list of choices is one card, and the ☰'s equal lines** (the owner, Nov
14, "B, equal lines"; DECISIONS, "One card for a list of choices, and the
menu's equal lines"). On the ☰'s sheet, each row its own rounded card and an
outlined Cancel under them: "Do we need everything to be in a pill? It
starts looking weird when everything is in one everywhere... look for all of
them across entire app. Not pill sliders but like the screenshot." EVERY
MENU SHEET OF THE SITE, the ☰'s, a post's ⋯ (yours and somebody else's), a
comment's ⋯ and a person's ⋯, holds its rows on ONE CARD, as the Pad's own
menu list draws it: the rows on it with nothing of their own behind them, and
between two Apple's thin line (the owner's "Apple's thin line", to the mock
beside no lines and three lines with depth): one screen pixel, from where the
row's words start to 16px before the card's edge, in `--row-line`
(`social.css`, "THE ⋯ SHEET" and "THE LINE BETWEEN TWO ROWS"). The risky rows (Report, Block, Delete, Remove from my post)
are a card of their own, 12px under the other; a comment's ⋯ holds only
those. THERE IS NO CANCEL under a menu sheet: its grip, a tap outside it, a
swipe down and Esc close it, as they close the Pad's menu. Report's reasons
are one card the same way. Kept as they were: Report's Cancel | Send report,
Mute's and Block's pairs, Make's two doors, Your face's three ways and the
Settings page's cards. The ☰ itself is three lines of one length. Skribl's
own sheets did the same on the Pad and Flip (Export's formats, Your drafts):
one look across the site and the editors.

**The four.** Simple: one thing to share, one card for it, one Gallery
(everyone's, the people you follow, or one person's), one place for your
things. Kind: nothing anybody made is lost, Likes and Drafts stay yours
alone, nothing covers a button. Playful: the drawing still draws itself in
every card, and your Gallery is your drawings as drawings. Powerful: Skribl
drops into skribls.net exactly as it drops into our site.

## 17. The map, part two: what any social site has

The owner, Nov 14, after the map's steps 1 to 5 were built: "Keep likes and
comments. Not sure how likes and comments work on pads/flips and posts?
Let's think about how that might work. Sign up is needed, reposts are
needed, push notifications (not sure what they are), Bookmarks I didn't mean
to say no to that. We need direct messages. We need all the things that any
social site has." Then "Yes" to the rule and the order below. Each piece is
mocked first, light and dark, phone and desk, and asked for before it is
built.

**One drawing, one conversation.** A post's hearts and comments are the
post's; its drawing has no count of its own. A drawing shown outside a post
(the Pad's own share, `/b/<id>`) keeps its own hearts and comments.
When an older drawing is posted (the composer's "Yours"), its hearts and
comments move onto the new post and its own page sends people to the post:
nothing is lost, and there are never two conversations about one drawing. A
drawing is in one post; sharing it again is a repost. A repost shows the
original, and its hearts and comments are the original's (as on Bluesky); a
quote post is a repost with your own words, or your own drawing. A Gallery
tile shows that one conversation's counts.

**Push notifications**, said plainly for the owner: the alerts a phone shows
on its lock screen ("Rook liked your drawing") when the site is not open. An
iPhone lets a website send them only once it is on the Home Screen, so they
follow step 7.

**The order**, one PR at a time, as part one:

1. The composer (the owner's yes, the morning of Nov 14): one Make sheet
   everywhere, words and a drawing; "Yours" posts an older drawing, its
   conversation moving with it. Quote posts reuse it. Built (below).
2. Bookmarks: save a post; yours alone. Built (below).
3. Reposts, then quote posts. Built (below).
4. Mentions: an @handle in a post or a comment links to that person and
   tells them. Built (below).
5. Finding people: search by name or @handle. Built (below).
6. Open sign-up, with what it needs to stay kind (limits for new accounts,
   the admins' tools); the owner's rules asked when it is mocked.
7. Add to Home Screen (part one's step 7), then push notifications. Both
   built: Add to Home Screen below, push notifications in section 19.
8. Direct messages: one to one, a drawing as easily as words, who may
   message you, and a requests inbox. Reshaped and built as DRAWN LETTERS
   (the owner's yes, Nov 26, A for all six: between two people who follow
   each other, no requests inbox; sections 44 to 46). A Flip letter is next.
9. The smaller things most sites have: pin a post to your profile (built:
   section 40), edit a post's words (shown "edited"; the owner's yes; built
   with its drawing: section 88), tags,
   download your data, and words that describe a drawing to a screen reader.

**The composer is built** (part two's item 1; DECISIONS, "The composer: one
Make, and an older drawing's conversation comes with it"). ONE MAKE,
EVERYWHERE: for somebody signed in, Make (the bar on a phone, the rail on a
desk) opens the composer on every page with the bar (`_compose.html`,
`compose.js`, `compose.py`). HOME HAS NO BOX AT THE TOP (the owner, Nov 14:
"Why not make as way to post? Do we need post at top?", then "All yes" to
the mock without it): Make is the way to post, and Home opens on its pill
and its posts, 164px higher. On
a phone it rises almost to the top and rides above the keyboard (social.js's
SocialKeyboard, which a comment's sheet shares: it reads the keyboard again
until it rests, since a phone can report a size the keyboard only passes
through and then say nothing; the owner's iPhone, Nov 14); on a desk it is
a 600px card in the middle. ON A PHONE IT OPENS CALM (the owner, Nov 20, with
two pictures: "Ours opens like 1st shot and should start like 2nd
screenshot"): the sheet itself takes focus, at its full height, and the
keyboard comes when the words are tapped; with a keyboard of its own (a
desk) the words take focus as it opens. Cancel at the top left, Post at the top
right, dim until there are words or a drawing; your face beside "Say something…";
the drawing under the words, playing, with Edit drawing and Remove; Draw,
Flip and Yours along the bottom, and the characters left (500). Draw and
Flip open Skribl's editor over it in compose mode, as Home's did. YOURS is
"Use one you made", the one pill Drafts | Drawings: a draft opens in the
editor that made it, over the sheet, with the draft on its canvas
(Skribl's `lib/composehost.js` `openDraft`, docs/INTEGRATION.md "A saved
draft, from your own list"), and Add to post attaches it; a drawing you
shared outside a post (link-only too) is attached as it is, and posted, it
is the post's drawing: ONE DRAWING, ONE CONVERSATION, its hearts and
comments moving onto the post in the same transaction, its own page
(`/b/<id>`) sending people to the post, Activity naming the post at
the times it always had (nothing new, nobody told twice). A drawing in a
post is not offered again. Signed out, Make kept its two doors into
Skribl's own Pad and Flip until Dec 9; since then it is this same composer,
its Post asking you to sign in (section 89).

**The page is Pad's** (the owner, Nov 14: "background color on /social? Here's
flip and pad", then "Yes, A", choosing the site to follow the editors rather than
the editors the site): the site's ground is the editors' column surface
(styles.css `--surface-raised`, #f7f5fa light since Nov 27, #f6f8fa before,
and #0f1218 dark) with its
purple glow at the top, one screen tall, and the browser's bar wears it
(social.css `--page`, base.html's theme-color; verify_socialsettings holds
both to styles.css).

    /make/yours            "Use one you made", a page of its tiles: ?tab=drafts,
                           or ?tab=drawings (and ?before=, Load more), as
                           {html, next, tab} (JSON); yours alone
    /posts                 also {"words", "skribl": <your drawing's id>}: an
                           older drawing as a post, its conversation with it

**Bookmarks are built** (part two's item 2; DECISIONS, "Bookmarks"; the
owner's "All yes", Nov 14, to the mock's A, the fifth tab, and nobody told).
IN THE ⋯: "Bookmark" first in the ⋯ sheet's first card, on every post and on
a drawing shown outside a post (its own page's ⋯ is the same sheet), your own
too; its ribbon drawn in our pen (`_icons.html` `ribbon`) in the row's ink.
Once kept the row reads "Remove bookmark" and the ribbon is filled in the
small violet ink (--accent-ink, 8.26:1 on the card light, 8.39:1 dark; the
action's purple, --fill, was 2.99:1 on the dark card). None on what is taken
down or a drawing kept link-only, as the heart. The row under a post is
unchanged. A tap keeps it (or takes it away), the sheet goes down, and the
site's toast says "Bookmarked. It’s on your page, under Bookmarks." (or
"Removed from your bookmarks.") beside the ribbon, with Undo, clear of every
⋯ on the page (`SocialToast` `clear`); Undo puts it back and says so, with no
Undo of its own. Signed out, Bookmark raises the heart's small sheet,
"Bookmark this post?" ("Sign in, and it’s kept for you on your page, where
only you can see it.", Not now | Sign in, back to the page), and nothing is
kept. YOURS ALONE: a fifth tab on your own page, Posts · Gallery · Likes ·
Bookmarks · Drafts, never on anybody else's page or in its source (its
address sends anybody else to your page, as Likes'), listing what you kept as
Home's cards, newest kept first, Load more (`bookmarks.marked_page`). Hidden
from it, never deleted: a block either way, anybody taken down, a post taken
down (your own shows with its note, as on Home), a drawing its own page no
longer shows you (made link-only, deleted in Skribl). Somebody you muted
stays: you chose it. On a phone your own five tabs are SIZED TO THEIR WORDS
("Bookmarks" is wider than a fifth of a phone: about 24px between words,
16px at the edges; short of room the edges give first, then the tabs, never
past the screen); a desk keeps
equal columns; the pen's line (the owner's flourish since Nov 29, the tongue
since Dec 23) is the
chosen tab's own (drawn inside it), so it is under it before any script runs,
and tabs.js moves it on a tap. NOBODY
IS TOLD: no Activity row, no dot, no count anywhere; a page says only
whether one is the viewer's own (`data-marked`, theirs alone). One drawing,
one conversation: an older drawing posted through Yours takes its bookmarks
onto the post with its hearts and comments. Deleting a post, a drawing (on
the site) or an account takes its bookmarks, in code. The table is
`social_bookmarks` (a migration of the table and its indexes alone). Pad and
Flip: nothing changes in either.

    /p/<id>/bookmark                POST {bookmarked}: your bookmark on a post,
                                    kept or taken away ({ok, bookmarked})
    /b/<skribl_id>/bookmark         the same, on a drawing shown outside a post
    /@<handle>/bookmarks            Bookmarks, yours alone (anybody else: the page)

**Reposts and quote posts are built** (part two's item 3; DECISIONS,
"Reposts and quote posts"; the owner's "All yes", Nov 14, to the mock's five
asks and its defaults). THE ROW UNDER A POST is comment · repost · heart · ⋯
· Open › (a post's page and a drawing's without Open ›): the repost takes
Share's place, and Share… and Copy link are the ⋯'s. The repost is the two
arrows (`_icons.html` `repost`) and how many reposts and quotes, none at
zero, counted by the viewer as hearts are; once the repost is yours both are
in the small violet ink (--accent-ink, 8.26:1 on the card light, 8.39:1
dark). Three counts in the hundreds still fit a phone: the counted three
give a little of the room past their counts. A TAP raises its own small
sheet, the ⋯'s shape (`#repostSheet`): "Repost" ("Show it to the people who
follow you"), or once yours "Undo repost" ("Take it off your page and your
followers’ Home"), and "Quote" ("Repost it with your own words, or a
drawing", a pair of quote marks of its own); a drawing shown outside a post
shows Quote alone (only its maker posts it), and to its maker "Post it"
first, where Repost would be ("Put it in a post of yours, with your own
words", Follow's plus; the owner's A, Nov 24), which opens the composer
with the drawing attached as it is, for their own words (`compose.js`
post). Repost asks nothing more: the row lights
and its count moves at once, the count fading and the button growing round
the arrows (no toast; Undo is the sheet's own row). Signed out, "Repost
this post?", the heart's small sheet. A REPOST IS NO POST OF ITS OWN (one
drawing, one conversation): it is the original's own card, its hearts and
comments its own, with "Mira Lopez reposted" at its top ("You reposted" for
yours; the @handle's ink, 7.56:1 light, 8.59:1 dark), on Home's Following
for the people who follow the reposter and on the reposter's Posts tab,
merged newest first under the one cursor; Everyone shows posts only; the
same post twice in one page shows once, the newest; never by somebody you
muted or of their post on Home, nothing a block hides, nothing taken down.
A QUOTE is a post with the original small inside it (`_gallery.html`
`quote_card`): its author's name and @handle and when, its words two lines
at most, its drawing as the Gallery's still picture with "drawn in", one
link to the original. AND THE DRAWING IT LEADS TO, HOWEVER DEEP (the
owner's "all yes" to "Just a Border", Nov 16): an original with no
drawing of its own that is itself a quote shows the drawing its own
original has, through as many quotes as it takes, as a quote of a drawing
shows it, until a post the person looking may not see; Make's small card
the same. Inside a post's card the small card is a well, a clear lilac
and no line (D2; a chosen lilac since No dinge, Nov 16). Its own words, its own drawing, or both: a quote of
words alone has no drawing of its own. Quote opens the composer
(`window.SocialComposer.quote`) with the original small under the words,
"Add your words, or draw something…"; Post wakes once there are words or a
drawing; Make opens the composer without the quote. A QUOTE OUTLIVES WHAT IT
QUOTES: once the original is deleted, or hidden from the person looking (a
block either way, taken down), its small card says "This post is gone."
WHO IS TOLD: the original's author, in Activity ("Mira reposted your post",
to the post, several since you last looked one row; "Rook quoted your post",
to the quote, its words under it), each face wearing the arrows; Undo repost
takes its row away; nobody muted; neither lights the bell's dot. Deleting a
post takes its reposts and its quotes let go of it; an account the same, in
code. The data: `social_reposts` (who, which post, whose, when) and four
columns on `social_posts` (`is_quote`, `quoted_post_id`,
`quoted_drawing_id`, `quoted_owner_id`), `skribl_id` no longer required
(a migration of the table, the columns and their indexes alone). Pad and
Flip: nothing changes in either.

    /p/<id>/repost                  POST {reposted}: your repost of a post, made
                                    or undone ({ok, reposted, n})
    /p/<id>/quoted                  the post, small, as the composer shows it
                                    under the words of a quote ({html})
    /b/<skribl_id>/quoted           the same, for a drawing shown outside a post
    /posts                          also {"words", "quote": <a post's address>}
                                    or {"quote_drawing": <a drawing's id>}, with
                                    or without a drawing of its own

**Mentions are built** (part two's item 4; DECISIONS, "Mentions"; the
owner's "All yes", Nov 15, to the mock's three asks and its defaults). HOW A
MENTION LOOKS (A): an @handle that is somebody, in a post's words, a
comment's or an answer's, and a quote's own words, is a link to their page in
the small violet ink (--accent-ink, 600, never underlined: 8.26:1 on the card
light, 8.39:1 dark; 7.75:1 and 9.89:1 on a comment's ground), the words' own
size and line, so nothing else in the words moves. A handle that is nobody
stays plain words, and so does every one past the first ten people named in
one post or comment. The words are escaped first, as any words are, and only
the handles the post or the comment keeps as its mentions become links
(`mentions.said`); where the words are already one link (Activity's peek, a
quote's small card) they stay plain. A card's words are
no link of their own any more (a link cannot hold the links to the people
they name): a tap on them opens the post as the card's ground does
(posts.js), a tap on a mention opens the person and never the post, and a
drag that selects them opens nothing. THE LIST UNDER AN @: typing an @ in the
composer or in a comment's box (answers too) shows, right under the line
being typed and over what is there (nothing moves, the sheet is not pushed),
the people you follow first (their @handle, or any word of their name,
starting with what follows the @), then anybody whose @handle or name starts
with it (any word of it, since finding people, below), by name, four at most: each row 52px, their face, their name and
their @handle, on the mock's card (`mentions.js`, `_mentions.html`). Where
there is no room under the line (a phone's comment sheet, sitting on the
keyboard) it opens over the line, so on a phone it stays above the keyboard.
A tap, or Enter or Tab on the highlighted row (the arrow keys move it, Esc
closes the list and nothing else), puts "@handle " in where the typing was,
and the field keeps its focus. Nobody a block hides either way, nobody taken
down, never yourself. It fades in, and under Reduce Motion is simply there; a
screen reader hears a listbox of options (the field's aria-expanded and
aria-activedescendant). WHO IS TOLD: the person mentioned, in Activity,
"Rook mentioned you", a row each, their words under it in quotes, the post's
small picture (a comment's own drawing, else the post's), their face wearing
an @ on the follow badge's purple disc; it opens the post, or the comment on
its page, glowing; and it LIGHTS THE BELL'S DOT, as a comment does. Never
from somebody you muted (quiet, as their comments are), never through a block
either way (the link still shows; their page is nobody's to the one blocked,
as it was), never yourself, never about anything taken down or that you
cannot see. A comment on your post, or answering you, that also mentions you
is one row, the comment's; so is a quote of your post that mentions you, the
quote's. KEPT AS TYPED: `social_mentions` (who was mentioned, the handle as
typed, who wrote it, in a post or in a comment, exactly one, a CHECK; whose
the post is or what the comment is on; when), written in the same transaction
as the post or the comment, and an edited post's are its words' as they are
now (section 88: somebody named before keeps their row and its time,
somebody named newly is told); the link goes to the person by
their id, so a handle that changes never breaks an old one. Read once a page
for all its cards, once for all its comments. Posts written before mentions
keep their words plain: nothing works mentions out of old words (a migration
of the table, its indexes and one index on the people's names in small
letters, alone). Deleting a post, a comment (every way one goes) or an
account takes its mentions, in code. Pad and Flip: nothing changes in either
(mentions are the site's words; Skribl's own titles take none).

    /people/suggest?q=<what        follows the @>
                                    the list under an @: {people: [{handle,
                                    name, face}]}, four at most; signed in
                                    (401 otherwise), 600 an hour

**Add to Home Screen is built** (part one's step 7, part two's item 7;
DECISIONS, "Blooby on the Home Screen"; the owner, Nov 15: "Let's do the home
icon so I can get full screen on my iPhone", then "All yes" to the mock).
THE SITE'S OWN APP: every page of the site's links the site's own manifest
(`/social/manifest.webmanifest`, a route so its URLs follow the mount
points): Blooby, opening on Home, standalone (full screen, no browser bar),
the site's dark ground; its scope the folder the site and Skribl's pages
share, so the Pad, Flip and the Library a post or Make opens stay inside
the app. THE ICON IS BLOOBY.APP'S (the owner's pick, Nov 13: waving Blooby
on the lilac, no star, 82% tall; filed in `docs/brand/`), drawn from his
strokes by `harness/tools/blooby.py site-icon` into the site's own files
(`social/static/blooby-icon-*.png`): the touch icon, the page icon, the
manifest's, and Blooby in small on the sign-in pages, the kind pages and
Activity's empty state. (Since Dec 15 the Home Screen's icon, the manifest's and
the touch icon are Gw2, section 127; the waving Blooby stays Blooby in small.) Skribl's pages keep Skribl's manifest and icons
(Skribl, Blooby on the white star, opening the Pad). HOW YOU ADD IT: on an
iPhone or an iPad in Safari, the ☰ on Home and the Gallery has Add to Home
Screen right under Settings (Sign in, signed out); it lets the ☰ go down and
the steps rise (the site's own sheet: the icon and its name as the Home
Screen shows them, iOS 26's three steps, "It may ask you to sign in once
there, with your passkey", Got it). On Android the row shows once Chrome
offers its own install, and asks Chrome. A desk sees neither. FROM THE HOME
SCREEN the same row says Reload, as there is no browser bar to reload with.
The Pad's and Flip's own steps say iOS 26's too. THE SPLASH (the owner, Nov 15,
with Bluesky's: "make a splash screen load first and show blooby", on the dark
ground "with no stars", then "All yes, B with the stage spotlight"): the app,
once a launch, opens on the night ground (the site's dark ground deepening to
a deep purple). Since Dec 5 it opens in the dark (the owner: "the word
"blooby." draws the word, then the light goes on revealing blooby standing
there. He jumps and lands. The pink blush period after the word blooby
winks. Opens the apps homepage."): the first time, "blooby." in the site's
purple writes itself under the stage (its middle at 70% of the screen) and
its blush period falls, squashes and pops back as skribl's i-dot does; then a
lamp over the stage warms up and its narrow cone in the icon's lilac comes up
on Blooby, standing in its pool; he jumps with his hands thrown up (the
Posted! card's seven poses, drawn by the real Pad without the badge, the last
just him with his arms up, each lit by the lamp from above) and lands back in
it; and as he lands the period winks. Later launches have the word already
there in the dark, and the period blinks. Then it fades into the page
(`splash-boot.js` decides before the first paint and asks for the show's two
pictures, `splash.js` paints the night, the lamp and its light, with a speckle
so no stripes, and plays the show, the word with Skribl's player; a tap skips
it, under Reduce Motion the light comes up on him still, a picture that does
not come never holds the page, and the page's own drawings wait for it).
The replay link (the owner's "Sure", Dec 5, as the editors' hello has
`?hello=again`): any of the site's pages opened with `?splash=again` plays
the first-time show, in the app or any browser's tab, on every load that
carries it. Since Dec 11 a person's first visit to Home in a desk's browser
plays the first-time show too, once (section 97). The light is what lets his dark outline show (standing, 4.5:1
and more for nearly all of it; in the air, where his hands reach the cone's soft edge,
1.8:1 and more for nearly all of it; 1.1:1 on the night alone). The Pad's and Flip's hello at blooby.app falls the same way
now. THE APP'S TOP EDGE (the owner, Nov 15: "the top bar is fuzzy on top"):
iOS 26 lays a glass blur over the top of a Home Screen web app; in the app
(`is-app` on <html>, from `splash-boot.js`) every page has a 6px strip of its
own ground fixed at the top, which WebKit reads as an opaque edge and so draws
no blur there. It cannot be seen: the page scrolls under it as under the
phone's bar. The Pad and Flip, which open inside the app, have their own
since Nov 15 (Skribl's, styles.css: `data-skribl-app`, marked before the
first paint by `_skribl_app_boot.html`); nothing of the site's reaches them.

    /social/manifest.webmanifest    the site's web app manifest (Blooby,
                                    opening on Home)

**Finding people is built** (part two's item 5; DECISIONS, "Finding people";
the owner's "All yes", Nov 15, to the mock's A and every default). THE
GALLERY'S SEARCH FINDS PEOPLE TOO: its box says "Search people and drawings"
(to a screen reader too), and with a search a People section comes first, up
to three people, then "See all" when there are more, then Drawings, the tiles
as before; no search, the Gallery as it was. It sits in the part of the page
that fades, so a search's people come and go with its tiles, changed only
while they can't be seen; Following | Everyone and New | Hot change the
drawings alone. A PERSON IN THE RESULTS is the mock's row, 64px: their face
(44px), their name (17px 600, the first ink) and their @handle (15px, the
second), cut with … only when they don't fit, and Follow exactly as on their
page (Follow, Following, asked once to unfollow; signed out, the sheet that
asks you to sign in, coming back to the search as it is); a tap anywhere on
the row but Follow opens their page; your own row has no Follow, as your own
page has none. WHO IS FOUND: anybody whose name, by any word of it, or whose
@handle starts with what was typed ("pa" finds Theo Park; "ar" finds nobody
by the middle of his name), case, accents and a leading @ put aside, and
anything else that is not a letter or a digit read as a space; the people you
follow first, then everybody else, each by the word that found them; nobody a
block hides either way, nobody taken down, signed out too; somebody you muted
is found (their page stays open to you). SEE ALL is the same page asked for
the people alone (`?who=people`): "People", the box, twenty a page and Load
more, no pills, the address shareable and the back button going back to the
Gallery's search as it was. THE WAYS OF FINDING SOMEBODY are rows of their
own, `social_people_words` (their name from each of its words on, and their
@handle, folded), written in code with the name, on joining and in Edit
profile, so a name changed is found by its new words at once and never by
its old; every read is on an index (your follows and their ways, then
everybody's ways), the same few a page however many are found. The people
already on the site are given theirs in code, never by the migration (a
table and its indexes alone): `flask social words --write`, which
gunicorn.conf.py runs once each start right after the site's chain, and
anybody may run by hand (without --write it says how many have none). The
list under an @ (mentions) finds the same people the same way. Pad and Flip:
nothing changes in either (Skribl's own /gallery keeps its own search).

    /explore?q=<words>              the Gallery: People first (three), then
                                    Drawings
    /explore?q=<words>&who=people
                                    See all: the people alone, twenty a page
    /explore/more?q=<words>&who=people[&before=<cursor>]
                                    a page of them ({html, next}); and a new
                                    pick's /explore/more brings {people}, its
                                    People section

SEARCH OF ITS OWN (the owner's "Yes to all", Nov 22, to round two of the
"Blooby and Search" mock): the magnifier in a phone's bar, which holds five
places with Make in the middle (Home, Gallery, Make, Search, You), and on a
desk's rail under the Gallery. Its page finds what the Gallery's box finds,
without the Gallery's pills (everyone's drawings, newest first), its See
all its own; before a search, the recent searches kept on the phone
(search.js: the words searched and the people opened, newest first, ten at
most, an × each and Clear all); nothing searched yet, one quiet line. The
Gallery's box stays. DECISIONS.md, "Five places and Search of its own".

    /search                         Search: the box; before a search, the
                                    recent searches or the quiet line
    /search?q=<words>[&who=people]
                                    what the box finds; See all: the people
                                    alone, twenty a page
    /search/more?q=<words>[&who=people][&before=<cursor>]
                                    as /explore/more, for Search; no words,
                                    nothing (the page shows its list)

## 18. The comment thread (the owner's yes, Nov 17; built in three steps)

The owner, Nov 17, with a picture of another site's comments: "take a look
at this comment format. does it look like it would work for what we are
doing? ours looks a little sloppy?", then, with a second picture of bordered
comments, "also consider the bordered comment to show separation?". Three
mocks followed, each answered, and a yes to the last. The owner's weekly
limit ran out at the yes, so this section began as the plan; its three
steps are built now ("Built: step 1", "step 2" and "step 3", at the end),
and section 10 says what step 1 changed there. Each mock shoots the site's own post page on a phone and a
desk, light and dark, with now beside the options:

- [The Comment Thread](https://claude.ai/artifact/QmpBByK9hUwrZLxn317sCa):
  now, A (open) and B (bubbles). The owner: "I like B, bubbles, but I think
  it should have the same choices as a post - reply, likes, repost,
  bookmark, copy link, share, delete. don't you think? "reply" works better
  than answer to me also. no need to show the words on a phone. also how
  would you handle a reply to a reply to a reply and so on? mock that first"
- [Replies to Replies](https://claude.ai/artifact/AgEnrGVMviaEFRms6ZWPmt):
  one level (with the @name), two levels and every level, and the post's
  choices on every comment. The owner pointed to Bluesky instead: "(which
  goes more than 2 deep (which is too far for us), but see on the first one
  where it says Read 2 more replies - then the second shot opens that screen
  to the reply and shows the replies to that reply."
- [Read More Replies](https://claude.ai/artifact/XbQmHKjA2swkoMkCwfdUjo),
  the yes: two levels, then "Read N more replies", which opens the reply's
  own page, built in three steps. The owner: "I like it. not sure how you'll
  handle drawings in there, but.. what I would like to do is say yes to this
  most recent mock".
- [A Comment Shared](https://claude.ai/artifact/4XKrYxE3894YErstqr88NW),
  step 3's own (Nov 17): a comment away from its thread, reposted on Home,
  quoted, kept in Bookmarks. A (the way to it above, as on its own page) or
  B (alone, with "On Ben's post" under its name), and quoting a comment or
  Repost only. The owner: "All yes" (A, and quoting).

`harness/tools/mock_comments.py` shot the last one and shoots it again: the
mock's look laid over today's page, with nothing in the app changed. Start
the next mock from it.

**What the yes says.**

- **Bubbles (B).** A comment's name, time and words sit in a bubble: the
  site's card (`--card`) with its lilac edge (`--card-edge`, one screen
  pixel) and its lift (`--card-drop`), as a post's card wears. It is 18px
  round and as wide as its words. The lift is not decoration: in light, a
  white card on the near-white page is 1.06:1, and Just a Border asks for
  1.08:1 or a lift. The words read 18.0:1 light, 14.1:1 dark. There are no
  divider lines between comments. The glow on a comment you came to stays
  visible, because the bubble is not lilac.
- **A face not drawn yet shows its initial** in the site's disc (`--tint`,
  the letter in `--accent-ink`: 6.5:1 light, 6.9:1 dark). The count beside
  "Comments" sits in a small pill of the same lilac.
- **The thread's line** is a soft lilac, 2px of `--card-edge` (1.47:1
  light, 1.45:1 dark: there to be followed, not read). A reply hangs from it
  on a curve out of the face it answers. Each line stops where its branch
  stops, so none hangs past the last reply.
- **The post's choices on every comment.** Under each bubble is the post's
  own row with its icons: Reply, Repost, Like with its count, and ⋯ (7.1:1
  light, 10.1:1 dark). The ⋯ opens the post's sheet, titled "This comment":
  Bookmark, Copy link, Share…, then Report this comment on somebody else's
  or Delete comment on your own. On your own post or drawing, Remove from
  my post stays, as today. There is no thumbs-down: a dislike count on
  somebody's comment isn't kind.
- **"Reply", never "Answer"**, wherever the site says it:
  - the button;
  - the box ("Reply to Eli…"; on a phone, the sheet "Reply to Eli");
  - the drawing's sheet ("Draw your reply");
  - signed out ("you can reply to…");
  - the muted line ("Someone you muted replied.");
  - Activity ("replied to your comment", "replied with a drawing").

  Today's words are in `social/templates/social/_comments.html`,
  `social/static/comments.js` and `social/templates/social/activity.html`.
- **Icons alone on a phone** ("no need to show the words on a phone"). On a
  desk, "Reply" is spelled out beside its icon. Every button stays a 44px
  tap.
- **Two levels, then "Read more".** (The owner turned this to one level,
  everywhere, at the step 1 answers, before it was built: "Built: step 1",
  below.) A comment, its replies, and replies to those: that is as deep as
  a thread goes. Each level costs 48px of the
  words' room: 322, 274 and 226px on a phone, 292, 244 and 196px on a desk.
  It never gets less, however long the talk goes. Under a second-level
  reply whose talk goes on, "⊕ Read N more replies" sits on the thread's
  line: the row's second ink (`--ink-2`) with an 18px circled plus, a 44px
  tap, 7.1:1 light, 10.1:1 dark. N counts every reply under it, at any
  depth, that the viewer may see.
- **A reply's own page.** "Read more" opens the page of the reply it sits
  under, and the reply becomes the post, as on Bluesky. The header says
  "Reply", and back goes where you were. The page, top to bottom:
  1. The way to the reply, small and joined by the line: the post (or the
     drawing), the comment, and each reply on the way.
  2. The reply itself, as big as a post: its 48px face, its words, its full
     time, and its row with its counts.
  3. "Replies" with its count, then its replies, two levels again, each
     deeper branch with its own "Read more".

  Every comment and reply has such a page, so any of them can be linked and
  shared.

**Drawings in a thread: mock first.** The owner, at the yes: "not sure how
you'll handle drawings in there". A drawn reply (section 10's: 150px wide in
its own shape, with the player's line under it, fetched only when tapped)
is not in the mocks. The plan to mock, before anything is built:
- **In the thread:** the drawing sits inside its bubble under the words,
  still 150px. That fits even at the second level (226px on a phone, 196px
  on a desk).
- **On a reply's own page:** a drawn reply is the post, its drawing as big
  as a post's (on a desk, on the drawing's side).
- **In the way to it above:** a drawn comment shows a small still picture
  beside its words.

The same mock asks three smaller questions the build needs, each with a
default:
- **Deleting a reply that has replies.** Today a comment goes with its
  answers; the alternative is a "deleted" place that keeps the others'
  words.
- **What Copy link gives.** The default is the comment's own page.
- **The header on a top-level comment's own page.** The default is
  "Comment".

**The build, in three steps.** Each step is its own PR, with checks that
read its paint against its tokens in light and dark, shown red on today's
look before they pass. Each step shows only what works: no button waits on
a later step.

1. **The thread and its pages.** Bubbles, initials, the count pill, the
   lines, "Reply" everywhere, two levels, "Read more", a reply's own page,
   and the row with Reply and ⋯ (Copy link, Share…, Report or Delete).
   The data changes too. Today a reply to a reply is filed under the first
   comment (`parent_id` is always a top-level comment's; section 10), so a
   reply has to start keeping the reply it answers. That is a new column,
   empty for the replies already there, which stay at the first level, as
   now.
2. **Likes on comments**, counted, and shown in Activity.
3. **Repost and bookmark a comment.** A reposted comment shows as a card
   that opens that comment.

**Where it lives.** The site only: comments are the site's, so Pad and Flip
don't change (not for Flip: Flip has no comments of its own). Both pages
that carry comments get it: a post's and a drawing's shown outside a post
(`/b/<id>`). `harness/verify_socialcomments.py` is the suite it
extends.

**What Bluesky does**, from its code (github.com/bluesky-social/social-app),
read for the mock:
- **Two views.** The default follows one chain of replies, up to 10 deep
  (`LINEAR_VIEW_BELOW`). "Tree" view, the one in the owner's screenshot,
  shows every branch: 4 levels on a phone and 6 on a desk (`TREE_VIEW_BELOW`,
  `TREE_VIEW_BELOW_DESKTOP`). Its faces are 24px, where the chain view's are
  42px, and its lines are 2px.
- **"Read N more replies"** (`ThreadItemReadMore`, a circled plus) sits under
  the last reply a branch shows. It links to that reply's own post page,
  where the reply is the post with its replies below.
- **Lines end where a branch ends.**

Ours keeps our 36px faces and our bubbles, and stops at two levels, so the
words never squeeze.

**The four.**
- **Kind:** no conversation gets lost or squeezed, and a good reply can get
  a heart.
- **Simple:** two levels, then "Read more"; a reply works just like a post.
- **Powerful:** any reply, however deep, has a page of its own to link and
  share.
- **Playful:** following a conversation down is a tap, not a squint.

**Built: step 1, the thread and its pages** (Nov 17; DECISIONS.md, "The
comment thread, step 1"). What the yes said, as above, but for its two
levels; what the drawings mock ([Drawings in the
Thread](https://claude.ai/artifact/BsQKU7AnAeDfAxxGNXCJyc), Nov 17) asked
and the owner answered ("All yes", "Yes to all": each as the mock picked);
then, at that answer, ONE LEVEL, EVERYWHERE, in place of the two levels:
"We don't want the whole tree visible until someone selects the reply. It
just shows replies then if reply is clicked you see all the subs", and,
after [The Folded Thread](https://claude.ai/artifact/3mefzDKSCqWZ2PuSFMhTVZ)
mock, "What I want is a list of direct replies first. If you click the
reply it opens up the tree level", "Yes, build it"; and what the build
decided where all of them were silent:

- **The data.** On `social_comments` (migration `3b76663f9417`):
  `answers_id`, the comment or reply a reply answers, at any depth, with its
  index (`ix_social_comments_answers_created`) and a foreign key; `gone`, a
  place's "deleted" or "removed"; `person_id` may be nothing now (a place is
  nobody's), and a CHECK says a comment is somebody's or a place.
  `parent_id` stays the top-level comment a conversation hangs under, so a
  page reads a whole conversation by one index. The replies already there
  keep an empty `answers_id` and answer their comment: no data work in the
  migration (v309's lesson), the first level, as before. Going down refuses
  while a place is there.
- **One level, everywhere** (`comments.thread`, `replies_of`, `_fold`): a
  list shows only the direct replies to what its page is about, a post's or
  a drawing's comments (newest first), a comment's replies (oldest first),
  each alone in its bubble with nothing nested under it. One with replies
  under it carries "⊕ Read N replies" on the thread's line (N every reply
  under it, at any depth, that the viewer may see), which opens its own
  page, as a tap on its bubble does (not on a link, a button or its
  drawing, which plays; on a desk a pointer says so). Since Nov 18 the
  count stands by its talk cloud and each conversation is followed down
  under its comment ("Built: Bluesky's way, our look", below). Every reply in a list
  has a comment's room, 322px on a phone, 292 on a desk. A reply under one
  hidden from the viewer (a block, a takedown) is hidden with it, at any
  depth: not shown, not counted (`counts()` is a recursive read, one per
  kind, each step on the reply's own index), not a row in Activity
  (`chain_shown`).
- **Every comment's own page** (`/c/<id>`, `comment.html`): the way
  to it (`the_way`), it as big as a post and marked as the one you opened
  (below), then its own direct replies, all of them (no Load more), "Replies
  to Eli" and how many (every reply under it, at any depth). The header says "Comment" for a comment on the post and
  "Reply" for a reply. Back is the browser's own when you came from this
  site, else what it is on. A comment hidden from the viewer, or anything on
  the way to it, is a kind 404.
- **Replying.** A reply to one in a list is on that one's own page, so it
  joins its "Read N replies", which counts it and glows a moment (focus on
  it; since Nov 18, its count by the talk cloud, below). On a comment's own page the box replies to that comment, and a new
  reply lands last in its list.
- **Links land where a comment shows** (`comments.landing`): a comment on
  its post's or drawing's page, a reply on the page of what it answers,
  `#c-<id>` glowing there (Activity, Your Reports).
- **The row** in step 1 is Reply and ⋯ ("This comment": Copy link and
  Share…, both the comment's own page, then Delete comment, or Remove from
  my post and Report this comment). The heart is step 2's, Repost and
  Bookmark step 3's.
- **Drawings in a thread.** In a list a drawing sits in its bubble under
  the words, as wide as the bubble, which takes the whole room (the drawing
  294px wide on a phone, 264 on a desk), in its own shape, still, played
  only when tapped. On a drawn comment's own page its drawing is a post's
  (the whole width on a phone, the drawing's side on a desk), playing by
  itself as a post's does. On the way to a comment, a drawn one shows a
  small still beside its words (`comments.still`, the drawing's own still).
- **Deleting a comment or reply with replies under it keeps its place**
  (`comments.retire`): its words, its drawing, its mentions and whose it
  was go, and a quiet row stays, nobody's, a ring where the face was and
  "This reply was deleted" ("This comment…"; "…removed" when the post's or
  the drawing's author took it off), its "Read N replies" with it, so the
  replies under it stay where they are, at every depth. A place with nothing
  left under it goes, and so on up the way; one with nothing under it the
  viewer may see is not shown, and a place is never counted. It has a page
  of its own (the place as its head, its replies listed under it), nothing
  to reply to and nothing in a ⋯. In a list the place glides in where the
  comment was (`becomePlace`).
  Deleting an account does the same for each of its comments with somebody
  else's replies under it.

`harness/verify_socialcomments.py` sections 38 to 46 hold it; sections 3,
4, 5, 7, 9, 13, 16, 21, 22, 23, 25, 27, 28, 32, 33, 34, 36 and 37 moved to
its words, its one level and its places.

**Built: step 2, likes on comments** (Nov 17; DECISIONS.md, "The comment
thread, step 2"). The yes showed the heart in every comment's row; nothing
new to mock:

- **The heart** in every comment's row, in a list and on a comment's own
  page, between Reply and ⋯ (step 3's Repost will come before it): the
  post's own heart (`_comments.html` `comment_heart`, `likes.js`), its
  count beside it, none at zero, 44px. A like on a comment keeps no moment:
  `likes.js` reads no player for a heart in a comment, so the post's line
  gets no dot from it.
- **The data.** `social_likes.comment_id` (migration `5beec18dc5fe`), its
  foreign key, two indexes (once a person a comment; a comment's likes
  newest first) and the CHECK widened to a post, a drawing or a comment,
  exactly one (on PostgreSQL added NOT VALID). `owner_id` is the comment's
  author. No data work; going down refuses while a like on a comment is
  there.
- **Who may** (`/c/<id>/like`): as on a post, on a comment the person
  may see (`comments.seen`), not taken down and not a place. Counted by the
  viewer (`likes.stats`, a third kind), nobody hidden from them.
- **Activity**: the comment's author is told, "Mira liked your comment",
  "Mira and 2 others liked your comment", grouped as a post's likes, their
  comment's words under it, the small picture of its drawing, else of what
  it is on, opening the comment where it shows; quiet for the muted, never
  the bell's dot.
- **Deleting is said in code**: a comment that goes takes its likes, and so
  does one that keeps its place (a place is nobody's, nothing to like); a
  post, a drawing or an account takes its comments' with them.
- **Not in step 2**: who liked a comment is nobody's page to list (no
  "Liked by" on a comment), and your profile's Likes tab stays posts.

`harness/verify_sociallikes.py` section 16 holds it, section 11 its data;
`verify_socialauth.py` pins its PostgreSQL DDL.

**Built: step 3, repost, quote and bookmark a comment** (Nov 17;
DECISIONS.md, "The comment thread, step 3"), from the owner's "All yes" to
A Comment Shared (A, and quoting):

- **The row** under every comment, in a list and on its own page, is Reply ·
  Repost · the heart · ⋯. The repost is the post's (`_post.html` `repost`,
  `posts.js`): how many reposts and quotes, none at zero, lit in
  `--accent-ink` once yours; a tap raises the post's own sheet, Repost (or
  Undo repost) and Quote; signed out "Repost this comment?". None on a place,
  on one taken down, or on anything taken down on the way to it.
- **The ⋯ has Bookmark first** ("This comment": Bookmark, Copy link,
  Share…, then Delete comment, or Remove from my post and Report this
  comment): "Bookmark", then "Remove bookmark" once kept, with the post's
  toast and Undo (`posts.js` `window.SocialMark`, which `comments.js`
  calls); signed out "Bookmark this comment?". Nobody is told and nothing is
  counted, as a post's.
- **A comment out in the world** (A): reposted on Home's Following and the
  reposter's Posts tab, or kept in Bookmarks, it is a card of a post's
  shape (`_post.html` `comment_card`, `comments.world_cards`): "Ana Reyes
  reposted" at its top (a repost's), then THE WAY TO IT as on its own page
  (`_comments.html` `the_way`: what it is on with its drawing's still, then
  each comment it answers), its faces centred in the card's 44px column so
  the thread's line runs straight down into the card's face and meets it at
  its edge; then its face, name, @handle and when, its words, its drawing as
  a post's card's (its line waiting for the first play), and the post's row:
  its replies (every one under it the viewer may see), repost, heart, ⋯
  ("This comment", the post's sheet with a comment's words and routes:
  Report into the queue as a comment, Delete at once and the card folds
  away) and Open ›, its own page, which a tap on its ground opens too.
  Home reads posts' and comments' reposts in one query
  (`reposts.reposts_before`), the same comment twice in a page once, the
  newest; Everyone holds posts only. A comment's card is drawn only while
  its page would show it to the viewer (`comments.seen`): nobody hidden on
  the way to it, nothing taken down, never a place.
- **Quoting a comment**: the composer's Quote (`quote_comment`), the quote's
  small card the post's (`_gallery.html` `quote_card`) with "On Ben’s post"
  under its name (`.qt-on`, the second ink), one link to its own page, a
  drawn one's still; once it is gone or hidden from the viewer, "This
  comment is gone." A quote of a comment that went keeps
  `quoted_comment_id` 0 (`reposts.GONE_COMMENT`, no comment is 0), so it
  still says what it quoted; the column has no foreign key (a cycle the
  host's `create_all` cannot sort, and SQLite may give a deleted comment's
  id to the next), and every way a comment goes lets go of it in code.
- **Who may** (`/c/<id>/repost`, `/c/<id>/bookmark`, and for
  the composer's small card `/c/<id>/quoted`): as a post's, on a
  comment the person may see, nothing taken down on the way, no place
  (`reposts.comment_open`); once a person; your own; undone whatever became
  of it.
- **Activity tells the comment's author**: "Ana and 2 others reposted your
  comment" (grouped as a post's reposts, its words under it, opening it
  where it shows) and "Cyd quoted your comment" (the quote's words, opening
  the quote); never the bell's dot, nor a dot fading on Activity's own page
  (`activity.QUIET_KINDS`); quiet for the muted.
- **The data** (migration `36a8b352b347`): `social_reposts.comment_id` (its
  foreign key, `post_id` let be nothing, a post or a comment exactly one,
  once a person a comment, a comment's index); `social_posts.quoted_comment_id`
  and its index, the quote CHECK widened to a post, a drawing or a comment,
  at most one; `social_bookmarks.comment_id` (its foreign key, a post, a
  drawing or a comment exactly one, once a person a comment, a comment's
  index). CHECKs NOT VALID on PostgreSQL; no data work; going down refuses
  while a comment's repost, bookmark or quote is there.
- **Deleting is said in code**: a comment that goes, or keeps its place,
  takes its reposts and bookmarks and lets go of its quotes
  (`comments.retire`, `comments._drop`); an account its own reposts and
  bookmarks too (`reposts.drop_person_reposts`).

`harness/verify_socialreposts.py` sections 14 to 20 hold it;
`verify_socialauth.py` pins its PostgreSQL DDL.

**Built: Bluesky's way, our look** (Nov 18; DECISIONS.md, "The comment
thread, Bluesky's way"). The owner, Nov 18: "I want the replies to be
normal. Comment cloud shows how many replies. Click replies and replies
under that reply open up in the tree (nested) two deep". That tree was
mocked ([The Tree, Two Deep](https://claude.ai/artifact/Cq2iv1vL8sjSjPDTWDgcWV),
"Yes on all"), built, filmed and tried on a page of its own. The owner
then: "the tree thing gets weird with too many replies", "I want to go back
to the standard reply structure that bluesky uses, but with our look", and,
after Bluesky's own thread code was read (below), "yes, build it the
Bluesky way but keep our look for separation ... there won't be any of the
tree structure right?" Tried before it merged on [Bluesky's Way,
Ours](https://claude.ai/artifact/77WAuRNwDwVr3vKYFa5xCD).

**What Bluesky's default is**, read from its code (social-app, Nov 18):
its post page uses the linear view (the tree is an opt-in "lab" setting),
sorted "top". The post's direct replies are all listed. Under each, one
conversation is followed down: its top reply, the top reply to that, ten
deep (`LINEAR_VIEW_BELOW = 10`, `LINEAR_VIEW_BF = 1`), in the same column,
the avatars joined by a line. Where that chain stops with more under its
last, "Read N more replies" opens that one's own page. A reply's other
replies show only in its count, and tapping any reply opens its own page.

**Ours:**
- **The count by the talk cloud** says how many replies are under a
  comment, at any depth, that the viewer may see (`_fold`'s `more`). On a
  desk it takes the word Reply's place; a comment with none still says
  Reply. Reply still opens the box. Signed out, the count stands alone. A
  screen reader hears "Reply, 5 replies".
- **Each conversation followed down** (`comments._chains`): under each
  comment in a list, on a post's page and on a comment's own, its first
  reply (the oldest, so it reads as a conversation; we don't rank), the
  first reply to that, ten deep. All of it is in one column: our bubbles,
  every face the comment's, nothing stepping in. A drawing keeps its full
  width at every depth: 322px of room on a phone, 292 on a desk. A place
  (a deleted reply with replies under it) is walked through, as it is
  counted.
- **The line** is ours: 2px of `--card-edge`, straight down from face to
  face, into each face from the top of its room, never curving.
- **"⊕ Read N more replies"** (Bluesky's own words) where a conversation
  runs past ten: its circled plus on the line, a 44px tap, to the tenth's
  own page.
- **A tap on a comment opens its own page**, as before the tree.
- **Replying.** A reply continues a conversation where it is followed down
  to the one it answers, and that one had none: it lands right under it,
  glowing. Anywhere else the count by that one's talk cloud takes it and
  glows. Posting and deleting answer every count on the way up
  (`comments.tally`), so no count goes stale.
- **Pad and Flip** don't change: comments are the site's.

`harness/verify_socialcomments.py` section 47 holds it; sections 3, 5, 21,
32, 33, 39, 40, 41, 43 and 46 moved to the counts and the conversations,
and so did `verify_composer.py` and `verify_socialmute.py`.

**Built: the comment you opened** (Nov 18; DECISIONS.md, "The comment you
opened"). The owner, of a reply's own page: "it doesn't really let me know
that's the reply I'm seeing the replies for ... I don't want to make
another bubble... but something right?" Mocked as [The Opened
Comment](https://claude.ai/artifact/XeEzEbnyhN9eRPbJNN1yTr): A (a ring and
the name), B (a band and the name), and C, the owner's own "b with A's
ring too": "Yes to c". On a comment's own page:
- **The band**: the highlight's lilac at 70% over the page, from 12px over
  its face to 4px under its time, 14px past its column each side, rounded
  20px; no edge and no lift, so it is not a bubble. It was built solid
  (`--tint`, the token every highlight wears since No dinge); shown both,
  the owner picked the mock's softer one (Nov 18: "I like above
  screenshot"): 1.13:1 off the page in light, 1.26 in dark.
- **The ring**: 2px of `--accent-ink`, 3px round its face, as Skribl says
  "you are here" round your own; it also outlines a face that is an initial
  on lilac, which the band would swallow. A place has no face, and keeps its
  own empty ring.
- **"Replies to Eli"**: the heading under it says whose replies follow; a
  place's says Replies, a post's page Comments.
- **How**: the band is the page's own `::before`, laid in the grid's rows
  (`social.css`, THE COMMENT YOU OPENED), so no part moves into a box of its
  own and the scripts that reach the parts as the page's children don't
  change. On a desk with a drawing, the drawing keeps its column beside
  every row, and the band is in the words' column. The replies' row is the
  one that grows, so a drawing taller than the words' column stretches
  nothing in the band.
- **The way's line stops at the band's top edge** (the owner, Nov 18, from
  their phone: "The line should not go all the way to avatar, just to
  purple square edge above"): it never crosses the band to the face.

Section 48 of `verify_socialcomments.py` holds it, read off the paint.

## 19. Built: push notifications (nudges)

The owner, Nov 18, asked what other things a typical social site has that
Blooby doesn't; push notifications came first, and the mock, [Blooby's
Nudges](https://claude.ai/artifact/JmZrCBievKeNREBNAyzMTk), asked four
things. The answer was "All yes": A, the dot's rule; A, a card in Activity,
asked once; a Settings card with a switch a kind; the number on the icon,
on; the words as shown. `social/push.py`, `social/static/push.js` and
`push-sw.js`:

    /social/sw.js               the service worker: shows a nudge, the number
    /push/subscribe             this device may be nudged
    /push/state                 what this device is nudged for, if anything
    /push/prefs                 one of its switches
    /push/test                  a nudge to this device now, and the answer
    /push/unsubscribe           this device, no longer

**What buzzes is what lights the bell's dot**: a reply to you, something
said on your post or a drawing of yours, a mention. Likes, follows,
reposts and quotes wait in Activity, unless a device's own switch says
otherwise. **A nudge is Activity's row, word for word**: after something
happens to somebody, their Activity is read as their page reads it, and the
newest new row of that kind is the nudge (`activity.sentence`, the words
`activity.SAYS` that the page shows too: "Ana replied to your comment",
"Mira and 2 others said something on your post"), with their words under it
in quotes, or a drawn reply's "Tap to watch it draw.", and a tap opens the
row's own link, where the comment glows. So whatever Activity leaves out (a
block either way, a takedown, somebody muted, a comment deleted meanwhile)
never buzzes either. Several on one post keep one tag, so the phone puts
the newest in the place of the last, and one Topic, so a phone that was off
is handed the newest only. A device is never told about a row older than
the newest it was told about, so something that makes no row of its own (a
muted person's comment) cannot buzz the row before it again.

**When it is sent.** The host commits a request's work once, at its end;
who should hear about it is noted on the session as the work is done
(`push.note`, from the places that write a comment, a mention, a like, a
follow, a repost and a quote), and only a commit that went through sends
anything, from two threads of the process's own, so a reply never waits on
Apple or Google and a request that failed tells nobody. The sending reads,
then lets go of the database (on SQLite a read holds the file's lock), then
talks to the push service, then writes what it learned.

**Where it may go.** Only to the push services browsers use (Apple's,
Google's, Mozilla's, Microsoft's), over https, never following a redirect:
nobody can make the site send to an address of their choosing. A push
service that says a device is gone (404 or 410) takes it away.

**Sealed and signed.** Each nudge is sealed for its device alone (RFC 8291,
aes128gcm; `verify_socialpush` holds it to the RFC's own worked example,
byte for byte) and signed as the site (VAPID, RFC 8292), with the
`cryptography` package the passkeys already brought: nothing new to
install. The signing key is the deployment's `SOCIAL_VAPID_KEY` where it
sets one (a PEM, or 32 bytes in base64url), else made from its
`SECRET_KEY`, the same every time for the same secret: nothing new to keep.
A new `SECRET_KEY` is a new key: the old devices go as their push services
refuse them, and each is made again the next time its person turns nudges
on. Push services charge nothing.

**It lives with the sign-in** (`social_push_subscriptions`, on the site's
own chain). Signing out here takes this browser's devices; Sign out
everywhere takes them all (and a device from before it is never nudged);
deleting the account takes them, in code. A device somebody else signs in
on stops being nudged for the one before: each new sign-in's pages ask
`/push/state` once (push.js keeps a mark of the sign-in, never the
person's), and a device kept for anybody else is let go. Somebody who turns
nudges on there takes it, starting at the dot's rule again. Ten devices a
person at most; the oldest goes.

**Asked once, in Activity** (A). A card under Activity's heading: Blooby's
Home Screen icon, "Hear when someone answers you", what buzzes and what
waits "on this phone" (tablet, computer: this device's word), Not now and
Turn on. It shows only where this device can be nudged, was never told no,
is not nudged already, and nobody said Not now on it. Not now puts it away
for good on this device; Turn on asks the browser from the tap (an iPhone
asks only then), and the card goes. It glides open over the list and away
again (the comments' fold); under Reduce Motion it is put there and taken
away at once. Opening Activity also clears the number on the icon and the
nudges already shown: everything in them is seen.

**Settings: you choose each kind.** "On this phone", in Notifications (a
place of its own since section 166; it stood under Theme), "What may nudge you when Blooby isn't open.", then a row a kind with
Theme's own switch (On, Off): Replies and comments, Mentions, Likes, New
followers, Reposts and quotes, and The number on the icon, the dot's rule
pressed. The choices are this device's, as the permission is. Before it is
on, the card offers Turn on; told no, it says to allow notifications for
the site in the browser's settings; an iPhone or an iPad in a browser tab,
where no web page is nudged, is told that nudges come to Blooby on the
Home Screen, with Add to Home Screen (the ☰'s own steps); a browser that
cannot, says so. A switch moves at once; one the site did not take goes
back, and says so. The rows' thin line is the passkeys' (`--rule`), a shade
softer than the mock's.

**The number on the icon** is how many new things light the dot, set by
the service worker as each nudge arrives (where its switch is on), and
cleared by opening Activity.

**Send me a test nudge** (the owner's yes, Nov 18, after testing with their
own likes, which never nudge you): a button under the switches. It sends one
nudge to this device at once, "Hello from Blooby", "Nudges work on this
phone." (tablet, computer: push.js's word for the device), a tap opening
Settings, where it was sent from, never Activity, which has nothing of it
(the owner, after the first one on their iPhone: "it doesn't show in
activity"); `/push/test`. The line under the button says what the
device's push service answered, by name: "Sent, and Apple took it. Look in
your notifications.", or "It didn't go through: Apple answered 403,
BadJwtToken." with the service's own word, so a phone can be checked alone
and a refusal is never silent. A device its service says is gone is let
go, and the card offers Turn on again. Twenty an hour a person. A refusal of
a real nudge goes to the server's log, with the service's own word.

**Not tested here**: a real push service and a real phone. The suite's
stand-in push service is handed exactly what Apple's or Google's would be,
opens each nudge with the device's own keys and checks its signature; the
service worker is the real one, handed pushes through Chromium's own
DevTools. Nudges travel only from the live site; an iPhone needs Blooby on
its Home Screen. `verify_socialpush.py` holds the rest.


## 20. Built: Draw back, step 1

From the Draw back mock and the owner's "All yes", Nov 19 (DECISIONS.md,
"Draw back, mocked", which holds the eight choices). The one new verb:
answering a drawing by drawing with it. `social/drawback.py`, `posts.py`:

    /p/<public_id>/drawback           GET: the drawing to lay under the pen
                                      ({payload, first}), for the composer;
                                      open to you as a like asks, and one
                                      that can be drawn back on
    /posts                            POST with {draw_back: a post's
                                      address, payload: the answer's
                                      strokes}: the server joins the two

THE PEN after the heart under a post's drawing (one page), signed in, with
how many draw-backs. It opens the composer, which says "Drawing
back on Ana’s" at its top, and the Pad over it with her drawing faint under
the pen on her shape and paper (Skribl's `lib/drawback.js`, handed over by
`lib/composehost.js` underlay). THE SERVER JOINS THE TWO from her drawing as
Skribl stores it (`skribl.read_payload`): hers first as it plays, squeezed
to three seconds when longer, then his at his own pace. A draw-back is a
post (`is_drawback`, `drawn_on_id`, `drawn_on_owner_id`); its card says
"Drew back on Ana’s", her face small at the foot of his.

STEP 2 (DECISIONS.md, "Draw back, step 2"): Activity's "Theo drew back on
your drawing", the dot and the nudge (Replies); her post's strip of
draw-backs, newest first; and "Watch again" and Draw back rising at a
drawing's foot when its replay ends (Skribl's player says `skribl:ended`).

NO PEN WHERE IT CAN'T BE DONE YET (DECISIONS.md, "Draw back: no pen where it
can't be done yet"): a Flip that loops, keeps a page under or plays to a
beat, read when its post is made (`undrawable`: "loop", "under", "beat"); a
post from before keeps its pen, answered when opened (and so does a Flip
posted before Flips could be drawn back on, which said "pages", one from the
morning a page that draws itself was refused, which said "draw", and a
drawing posted before recolours could be drawn back on, which said
"recolors": section 43).

A FLIP, PAGE FOR PAGE (the owner's "all yes", Nov 25, to the Flip Draw Back
mock; DECISIONS.md, "Flip's Draw back, page for page: built"). The pen on a
Flip's card opens the composer and Flip over it: one empty page of his for
each of hers, in her order and at her timing (her holds, her pages per
second), on her shape, paper and picture, her page faint under the page he
is on and her pages faint in the page strip. Nothing adds, moves or deletes a
page, or changes her timing, while he draws back (each way in says so), and
the eraser is off. The server joins the two page for page
(`drawback.py` `_join_pages`): each of her pages with his on it, at her
speed, as one animation with both hands in it; behind the owner's switch his
pages are kept alone, pointing to hers (`_own_pages`), and Both, hers and his
play from the site as for a drawing (`_his_pages` for his alone). Her song
plays under both once posted, as on the Pad.

THE AUTHOR'S BACKGROUND AND MUSIC (DECISIONS.md, "Draw back: your own
drawing, and the author's background and music"): a draw-back keeps her
paper, her photo and her song, and the answer adds none of its own (refused
with why). The Pad shows her photo under the pen, the composer's preview and
the picture the post rests on show it, and her song plays under both. Where
Skribl keeps media in a store, the site reads hers back as data
(`skribl.read_payload(..., inline_media=True)`); the store keeps content
once, so the draw-back costs no more room.

WHAT IT SAYS OF ITSELF (DECISIONS.md, "What a draw-back says"; section 21,
choice 6): each hand's own drawing time is kept when it is made
(`social_posts.hands_json`), its line says them ("Drawn in 15 sec + 5 sec"),
its play button who and the whole ("Ana + Theo · 20 sec"), a Gallery tile
and a quote the whole. Nobody is named to a viewer any of them is hidden
from, nor once the drawing it answers is gone.

Her say (hide one from her post; who can draw back) is built (sections 24
and 25), and so are recolours (section 43).
`verify_socialdrawback.py` holds what is built.

---

## 21. Built: the walkthrough's mocks (the owner's "all yes", Nov 19)

A walkthrough of the site on a fresh copy (five made-up people, eleven
posts) put ten choices to the owner as a mock page
(https://claude.ai/artifact/MxPYZyHAtdR4hEg9YiXAuR), each with today beside
it; DECISIONS.md, "One repository (the owner's yes to A), and the
walkthrough's six mocks", lists them. "All yes." What each one built is said
where it lives above; this is the index.

- **1 and 2, inside a post:** the editors' menu has no Library and no Public
  gallery while composing, and the site's composer asks for no gallery tick
  ("A post is a drawing and words", above; docs/INTEGRATION.md).
- **3, "Draw back" in words:** on a post's own page the draw-backs' line
  ends in the words, the site's second button with the pen, there from the
  start ("No draw-backs yet") wherever the pen is offered; the row of
  buttons above it is not touched. (Since the Calm Post Page, Nov 20,
  section 23: the words are the answer bar's, and with nothing drawn back
  there is no line.)
- **4, a drawn comment:** at rest no taller than its page's own drawing (156
  by 277 under a post's 370 by 278 on a phone, where it stood 294 by 523),
  its line waiting and its play button the card's glass pill at its foot; a
  tap plays it and it grows to its room, gliding, and stays; one drawn wide
  is in its room from the start; under Reduce Motion it plays where it
  sits. Section 18's "as wide as the bubble, with its line" is what it
  grows to.
- **5, the thread:** 30px before a new conversation, 12 inside one (it was 12
  everywhere).
- **8, the repost sheet:** Quote wears a pair of quote marks of its own; the
  pen says Make, Draw back and Edit drawing.
- **9, faces:** one not drawn yet shows its initial on a post's card, a
  post's own page and in Activity (16px in a card's 44px disc, 19 in a
  page's 48, 11 in the small face at the foot of a draw-back's), in the
  small violet ink on the site's disc. A Gallery tile's 22px face stays
  plain. Lists of people (followers, who liked it, search, the blocked) are
  as they were: not in the mock, the owner's to say. Two faces sharing a
  row of Activity ("Juno and 3 others liked your post") stay plain too:
  they overlap, and a letter there was cut, the one behind by the face in
  front and a wide one in front by the heart (found taking the pictures of
  what was built; the mock showed rows of one face).
- **10, the Gallery's head:** Following | Everyone and New | Hot share one
  line, 8px apart, and the search box takes the next line whole, so
  "Search people and drawings" fits a 402px phone (217px of words in 304;
  it had 178). Signed out, New | Hot has the line.
- **6, what a draw-back says:** its line each hand's own time ("Drawn in 15
  sec + 5 sec · watching at 1×"; past three parts, the whole and how many
  people), its play button who and the whole ("Ana + Theo · 20 sec"; past
  four names, "Ana + 4 others"; the time alone where the drawing is too
  narrow), a Gallery tile and a quote's small card the whole. It said
  "drawn in 8 sec" under a cat that took 15. Kept on the post when it is
  made; one from before is said from the two drawings' own lines while its
  original is there. Skribl's player is handed the numbers (docs/INTEGRATION.md,
  "A drawing of several hands") and knows nothing of who.
- **7, loop:** Skribl's players draw the infinity sign for loop (the in-post
  player, the link page's, the Library's, the full-screen bar, the Pad's
  Repeat and Export's looping GIF: one picture by `verify_icons`). On the
  site it sat 38px above repost's two arrows in a ring, the same picture.
  Flip's "Loop this page" and the music drawer's loop keep the arrows:
  other verbs.

## 22. Built: the evening's six (the owner's "All yes", Nov 19, about 7:40 PM)

The page put to the owner that evening had four parts and six choices
(`DECISIONS.md`, "Yes to all to the seven ... the evening's mocks"); "All
yes" took the default of each. Built in four pull requests, each with its
entry in `DECISIONS.md` and its checks shown red first.

- **6, the pencil's line:** the little wave the pen draws in the Draw back
  icon wears `--brand`, the pen's line under the chosen tab; the pen stays
  in the ink of where it sits. One macro, so the row under a post, the
  draw-backs' title, "Draw back" in words and Activity's badge change
  together; on the pill that rises when a replay ends (the action's fill)
  the wave stays white (`verify_socialdrawback` 9).
- **4, a draft's tile on your profile:** a tap opens the draft inside a
  post (the composer's sheet with the editor that made it over it, the
  sheet not painted until Add), where it was a link out of the site to the
  editor by itself. Put away without Add, the sheet goes with it and you
  are on your drafts (`compose.js` `SocialComposer.draft`;
  `verify_socialprofile` 20).
- **5, a posted draft:** stays in Drafts, as it did. Nothing built.
- **1, Your hand inside a post:** the Text drawer's "Make yours" and "Edit
  your hand" open Your hand in a layer over the editor, which never leaves,
  where the composer's frame used to go there and come back as the editor
  by itself with the drawing gone. Skribl's own (`lib/handover.js`;
  `verify_text` 23, `verify_composer` 10); nothing of the site's changed.
- **2 and 3, How it works:** below.

### How it works, the site's own page (`how.py`, `how.html`, `how.js`)

The site had no door to any help: the ☰'s own note said "No Help row until
there is a Help page." Now `/how`, for anybody, signed in or not.

**Its doors.** The ☰'s first row on a phone (How it works, then Settings,
or Sign in for a visitor), and on a desk a tab in the rail above Settings
(above Sign in before that), lit on its own page as Home's is. A phone's
bar keeps its four places, and the page has no ☰ of its own.

**The page**, in the shape of the Pad's own How it works, so the two read as
one family: "How it works", "Blooby is where people talk in drawings.",
then three parts.

- *Watch an example.* Three drawings, each in Skribl's in-post player (the
  box a post has), 168px wide on a phone so the third shows there is more
  to the side: a drawing, a draw-back, a Flip. THEY ARE FILES, NOT POSTS, so
  they are there on a site with no posts yet: Skribl's cat and its bouncing
  Flip (its help's demos, named with `skribl_asset`), and the site's own
  draw-back (`static/how/drawback.json`): that cat, and a ball of yarn
  drawn on it with a real pen through the composer's Pad, joined as the
  site joins every draw-back. Each box keeps its drawing's shape before the
  drawing comes, so nothing moves; each play button says what its file says
  (the cat's 15 sec; the draw-back's two hands, 15 and 6, so 21; the
  Flip's 10 pages). The first draws itself once as the page opens, never
  under Reduce Motion; a tap plays one and stops another. If the files do
  not come, one line says so, with Try again.
- *People often ask.* Four rows, the question over its answer in the fewest
  words ("Post a drawing / The pencil, then Draw"), and a tap goes where it
  is done: the composer on this page; Home's Everyone, where the drawings
  are; your profile. A visitor reads the same four with nothing to tap, and
  one line says why ("You'll need an account for these, and Blooby is by
  invite for now."), Sign in beside it.
- *The drawing tools.* "The Pad" and "Flip", the editors' own How it works.
  Signed in, each opens that editor INSIDE A POST with its help showing
  (`SocialComposer.editor`, the same way in as a draft's tile: only the
  editor is seen, its × is back on this page, and Add starts a post with
  what was drawn), so nobody is sent out of the site to the editor by
  itself. Each is still a link to the editor's own address with `?help=1`,
  which is where a visitor goes: their only Pad is that page, as Make's two
  doors are.

**What it asked of Skribl** (docs/INTEGRATION.md, "Sending people to the
editor's own How it works"): the editors open their own How it works when
their address carries `?help=1` (the flag leaves the address), and when a
host's composer asks the editor it holds (`skribl:compose:help`). One
module for both editors (`lib/ask.js`).

`verify_socialapp` 11 holds the page and its doors, `verify_ask` 6 the
editors' side.

## 23. Built: the calm post page (the owner's "All yes to everything", Nov 20)

The owner, of a post nobody had answered: "It seems busy and disorganized.
When there are comments and drawbacks it looks better and makes sense ... I
don't want anything to ever look busy and confusing." Then, beside two
pictures of Bluesky: "Bluesky looks simpler. Most because there aren't the
more from images." And to the mock's five choices (the artifact "Calm Post
Page"): "All yes to everything. Make it smart and beautiful." That page had
three bold headings, two of them over nothing, seven things in violet, and
the same two actions offered three times each in three shapes.

**One answer bar** (`_comments.html` `answer_bar`; `social.css`, THE ANSWER
BAR), on every post's page, every drawing's and every comment's: your face,
a line that looks like a field and is a button, "Say something…" (a
comment's own page: "Reply to Eli…"), and Draw back where the post can be
drawn back on. It took the place of the round icon at a "Comments" heading's
end, of "Say the first thing", and of "Draw back" at the end of the
draw-backs' line. Nothing else on the page offers either in words; the row
of icons above is as it was.

- *A phone:* fixed at the foot of the screen, standing on the bottom bar,
  on the bar's own glass, 60px tall. The page keeps 60px more at its foot
  and the toast rises 60px higher there, so neither is ever under it. A tap
  on the line raises the box's sheet, as the icon did.
- *A desk:* in the column, 18px under the date, without the face. THE LINE
  BECOMES THE BOX: the two share one room, so the box glides open over the
  line while the line fades away under it; Esc or a press elsewhere folds
  it away and the line is back. What is under them moves by the
  difference, the box's room less the line's 44px.
- *The line is the site's card,* its ring and its lift, as a comment's
  bubble under it is. THE MOCK DREW IT WITH ITS RING ALONE, and in light
  that was a white box on near-white set apart by its line and nothing
  else (1.03:1 on a phone), which the owner ruled out on Nov 16 ("just a
  border"); `verify_socialreposts` 13 found it. The lift is the one thing
  built that the mock did not show.
- *Signed out,* the line is there by itself and raises "Say something?".
  A place (a deleted comment's own page) has no bar: it takes no reply.

**Small quiet labels** where bold headings stood: "3 draw-backs", "7
comments", and on a comment's own page "3 replies to Eli" (whose replies
follow: the owner's yes to C, Nov 18, kept), in the row's second ink, 15px
and semibold, each still a heading to a screen reader. AND NOTHING WHERE
THERE IS NOTHING TO LABEL: no draw-backs, no strip at all; no comments, no
label. The comments' label fades in with the first comment and goes with the
last, leaving once that comment's room has closed.

**No More from** on a post's page or a drawing's (`posts._post_page`; the
read behind it, `feed_page`'s one-person branch, went with it). Their face
and name open their page.

**When a replay ends** on the page (`posts.js`), Watch again rises alone on
the drawing and the bar's Draw back lights up in the action's own fill,
white on it, until it plays again: the invitation at the moment it is
wanted, said once. A card on Home keeps both pills, as before.

**The row's talk cloud** on a post's own page is a way down to the
comments. With none to go down to its own name is "Comment", and a tap on it
opens the box (`comments.js`), so it is never a tap that does nothing.

**Not changed:** Home, profiles, the comment sheet (it still opens ready to
type), the drawing's own bar and its "Drawn in… watching at 1×" line, which
are Skribl's player. The Pad and Flip: nothing of theirs.

**Measured as built** (a touch phone 402 wide, and a desk; light and dark):
the bar 402 by 60, its line 179 by 44 beside a Draw back of 139, 370 when it
is alone; "Say something…" 16px, 7.56:1 light and 8.59:1 dark; the labels
7.1:1 and 10.12:1; Draw back lit 5.33:1 in both. An empty post's page is
874px, one screen, where it ran 1117.

`verify_socialcomments` holds the bar, the box behind it and the labels
(sections 1, 12, 29 to 37, 40, 46, 48), `verify_socialdrawback` the bar's
Draw back, the strip and the replay's end (6, 7, 9), `verify_socialposts`
that More from is gone (3, 9). NOT TESTED HERE: Safari on an iPhone, where
the bar stands on the bottom bar above the home indicator and the keyboard
rises under the sheet; the owner's phone is the test.

## 24. Built: Her say, hiding a draw-back from your own post (Nov 20)

Approved on Nov 19 ("she may hide a draw-back from her post"), mocked on Nov
20 (the artifact "Her Say"), and answered that morning: "All yes to
everything." Four of its seven picks are this section; the other three (who
can draw back) are the next.

**The eye, on your own strip.** On your own post's page each draw-back's
tile wears the eye your Gallery tab has, the same button and the same two
drawings (`_gallery.html`'s, `eye.js`). It sits BESIDE THE NAME, never on the
picture: the tiles are 132px wide and what somebody drew back is often in a
corner. So your tile is 147px tall (the name's line is the eye's 44px) where
everyone else's stays 125. Here the chip is on the page, not on a drawing, so
it wears the second button's lilac with the eye in the small violet ink.

**One tap** hides that draw-back from your post. At once the eye crosses,
its chip says "Hidden", the drawing fades to 55%, and your page's own counts
follow: the label says what everyone else sees ("2 draw-backs"), one quiet
line under it says how many are hidden, yours alone ("1 hidden from your
post"), and the row's pen says one fewer. The site's toast says "Hidden. Sam
isn’t told." with Undo, never over an eye. The hidden one stays on your own
strip, faded, so you can find it: its eye brings it back any time ("Back on
your post.").

**For everyone else it is simply not on your post**: not in the strip, not
in its label, not in the pen's count, on your post's page and on Home's
card. With every one hidden nobody else has a strip there at all; you have
the one line and the faded tiles.

**Nothing else of it changes, and nobody is told.** It is still its maker's
post: on their page, on Home, on its own page, still saying "Drew back on
Ana’s" with the way to yours, still playing yours and then theirs. Its
maker sees it gone from your strip, as everyone does. No Activity row, no
dot, no nudge. Nothing is deleted.

**How it is kept:** the site's own flag on the draw-back
(`social_posts.drawn_on_hidden_at`, migration `a4c9e1b7d352`), set through
`/p/<its id>/shown` (`posts.drawback_shown`) with `{"shown": false}`.
Yours alone: the maker of the post it draws back on, with the page's token;
anybody else, its own maker among them, is answered 404, as is a post that
is no draw-back, one whose original is gone, and one taken down. `drawbacks()`
leaves it out of every count; the strip's read leaves it out for everybody
but you.

**Nobody else has any of it:** no eye, no hidden tile, no line, no `eye.js`,
no address to hide one, in the page or its source.

`verify_socialdrawback` 11 holds it. The Pad and Flip: nothing of theirs.
NOT TESTED HERE: Safari on an iPhone.

## 25. Built: Her say, who can draw back (Nov 20)

The other half of Her say, the same mock and the same answer ("All yes to
everything"): its choices 4 to 7. A post's maker says who can draw back on
it, post by post: **Everyone** (where every post starts), **People I
follow**, or **Nobody**.

**The one rule** (`posts.open_to`), read by everything below. Her own post
is always hers to draw back on, on Nobody too. Everyone is anybody signed
in. People I follow is whoever SHE follows now: unfollowed, their pen goes
(what they drew back before stays); following her lets nobody in. Nobody is
nobody else. Whether a drawing CAN be drawn back on is another question
(`drawback.drawable`), and so is whether somebody may see the post at all.

**Somebody who can't has no pen at all**, as on a Flip: none in the row (on
her post's page and on every card), no Draw back in the answer bar (its
line runs to the bar's end), nothing rising when a replay ends. Nothing
says why, and nothing about it is in their page or its source. The
draw-backs her post already has stay where they are, for everybody, with
their label.

**Both doors hold it.** The composer's way in (`/p/<id>/drawback`) and the
post itself (`posts._drawing_back`) each ask the rule again, so a page
opened before she closed it, or a draw-back begun before and posted after,
is refused: 403 `drawback_closed`, which the composer says as "That one
isn’t open for draw-backs right now."

**In her own post's ⋯:** a card of its own under the first, "Who can draw
back" with Draw back's pen, then SETTINGS' OWN PILL (`.theme-switch`; the
three choices each 44px tall and as wide as its words) and one line saying
what the choice means: "Anyone on Blooby can draw back on this.", "Only
people you follow can draw back on this.", "Nobody else can draw back on
this. The ones it has stay." A tap is the change, as in Settings: the tint
slides, the line changes, the site is told
(`/p/<id>/drawback-by`, `{"by": ...}`). If the site can't be told,
the pill goes back and the sheet says "That didn’t go through. Try again?".
Only there: not in the ⋯ of somebody else's post, of a Flip, or of words
alone. The same card is in the ⋯ of her post wherever it is a card (her own
page, Home), and every card of that post takes the choice.

**On her own post's page, one quiet line** while it is not Everyone: "Only
people you follow can draw back. Change" (or "Nobody else can draw back.
Change"), under the draw-backs' label; Change opens her ⋯ where the pill
is, and focus comes back to it. Where nobody has drawn back yet the line
stands alone under the date: on Nobody that is where it would stay, since
nobody else can make the first. At Everyone there is no line and it takes
no room.

**In the composer, under the drawing:** one quiet line, "Anyone can draw
back · Change", the whole line a button. Change opens the same pill where
the line stood, growing into its room (0.26s; a fade where it stands under
Reduce Motion), focus on the choice pressed. Post sends what is chosen
(`drawback_by`); left at Everyone nothing is sent. Put away and opened
again, the sheet shows the line again, saying the choice ("Nobody else can
draw back · Change"). A drawing removed takes its choice with it. The line
is there only while what is attached can be drawn back on, by the site's
own rule read in the page (`compose.js` `drawableHere`, held beside
`drawback.drawable` by the suite): a drawing from the Pad, an older drawing
from Yours, a draw-back (which is a post too); never a Flip, never words
alone.

**How it is kept:** `social_posts.drawback_by` (migration `c8d3f5a1e694`),
nothing for Everyone, `follow` or `nobody`; no data work, every post there
stays open. The pill outside Settings is placed by `social.js`'s
`SocialSwitch`; the words live in `_who.html` and nowhere else.

`verify_socialdrawback` 12 holds it (21 rows). The Pad and Flip: nothing of
theirs. NOT TESTED HERE: Safari on an iPhone.

## 26. Built: no strip of the page under a sheet on a phone's keyboard (Nov 20)

The owner's picture of the Make sheet on their iPhone showed Home between
the sheet's foot and the keyboard's own bar. The sheet rode above the
keyboard by being lifted whole, so its box ended where the keyboard began,
and what the keyboard's see-through bar uncovered was the page behind.

**Now the paper runs down behind the keyboard.** On a phone the sheet is
not lifted: a spacer the keyboard's height stands at its foot
(`.cmp-sheet::after`, from `--cmp-kb`, which `social.js`'s `SocialKeyboard`
keeps as before). What is in the sheet sits exactly where it sat, its tools
16px above the keyboard, and the sheet's own paper goes on to the screen's
foot. The small comment sheet does the same (`--cm-kb`). A desk's card
(900px and wider, a tablet with a keyboard on its screen among them) never
rode a keyboard and does not now: the spacer is a phone's alone.

Nothing else changes: the keyboard is read the same way, read again until
it rests, and a page that itself changed size takes the new reading at
once.

`verify_composer` 3 and `verify_socialcomments` 30 hold it on a stood-in
keyboard, by what is painted where the keyboard would be. NOT SEEN HERE:
this box has no phone keyboard; the owner's iPhone is the test.

## 27. Built: a screen's arrow goes where you were (Nov 20)

The owner: "there's no back button on so many screens. You end up stranded
a lot". Part one is the arrows the site has (a post's page, Activity, a
comment's own page). They are one rule now, in `social.js`:

- **The page you came from, when it is this site's**: the arrow
  (`a.top-back`) is the browser's own Back, so a post opened from the
  Gallery brings you back to the Gallery, from a profile to the profile,
  and Home opens where you had scrolled to.
- **Its own address otherwise** (a link somebody sent, a new tab, the app's
  first page): Home for a post and for Activity; for a comment's page, what
  it is on.

A phone's Home Screen app has no browser Back, so this arrow is the only
one there. It says "Back".

**Part two (the owner's "All yes" to the mock's A, the same evening): every
screen the bar does not lead to has the arrow**, at its top's start, with
the screen's name beside it, as a post's top: Settings, Edit profile,
Delete account, How it works, the three rules pages, an admin's Invites and
Reports, and somebody's profile (before their @name). The page's big
heading leaves a phone where the top says it (`.page-head.in-top`; a screen
reader's still, and a desk's). A door screen (Sign in, Join, Add a passkey)
keeps the mark in the middle and has the arrow at the top's start. Home,
the Gallery and your own profile have none: they are where the bar leads.
A desk shows no arrow anywhere.

**The mark's ink is in the middle, not only its link** (the owner, the same
evening: "blooby. Does not look centered, does it?"). The link is 76px wide
for a 61px mark, which stood at the link's start, 7.75px left of the
screen's middle; under 900px a door's link holds the mark in its own middle
now (`body.focus .top .brand`). A desk's door has the mark at the page's
start, as the rail does.

Opened with nothing behind you, each goes to the screen it belongs to:
Settings and Edit profile to your profile, Delete account to Settings, the
rest to Home (Join and Add a passkey to Sign in).

`verify_socialposts` 21 holds both parts, with `verify_socialcomments` 40.

## 28. Built: each row of a grid of tiles on one faint band (Nov 20)

(Since Nov 21 the colour is a tile under each drawing, not a band under each
row: section 33. What follows is the band as it was built.)

The owner, of the Gallery in dark: "anything like this with rows should
maybe have slightly diff color under each [row]. Almost imperceptible but
enough so you can tell where top and bottom are.. each row distinct". A name
sits 8px under its own picture and 18px over the next row's, and a drawing
on dark paper has no edge on the dark page.

**Under every row, one flat band** (`.gal-grid > *::before`): the token
`--row-band` (the page's own colour stepped about one part in twelve, solid;
`--row-band-sheet` on a sheet's paper), 8px out past the grid, 7px over the
pictures, 8px under the names, the page showing between two rows. No line,
no blur. The row's own cells draw it, each to its share of the row; a last
row that is not full is still a whole band.

It is wherever the grid is: the Gallery, a profile's Gallery and Drafts
tabs (your own, where each tile sits in a cell with its eye), the front
door, and Make's "Use one you made".

`verify_socialposts` 22 holds it, read off the paint.

## 29. Built: crisp, three heights, and nothing soft at rest (Nov 20)

The owner: "I want to minimize shadows to create depth and keep it crisp
and luxurious. Shadows seem blurry and kind of muddy the page." Their "All
yes" to the crisp mock's B. Depth on the site is three heights now, and a
soft shadow (more than 2.5px of blur) is only for what floats:

- **On the page** (a post's card, a tile, a panel, the answer line, the
  comment box): the edge and one line of shade under it, 1px with no blur
  (`--card-drop`). In dark, a line of light inside the top edge. A
  comment's balloon (a bubble until Nov 27, section 51) is its drawn line
  alone.
- **In a card** (the drawing in a post's card, a comment's balloon or the
  comment box): the edge alone. A drawing on the page itself (a post's own page,
  How it works, the front door, a sheet's paper) keeps the page's line
  (`--draw-lift`).
- **Floating** (a toast, the list under an @): the one shadow, short and
  close (`--float-drop`). A sheet casts nothing and has a line of light
  along its top (`--sheet-top`). The play pill on a drawing has a hairline
  and 1px/2px (Skribl's `inlineplayer.css`, so wherever that player is).
- **The fill** (Make, Post, Follow, Draw back lit): enamel, no glow
  (`--fill-drop`).

**Before adding a shadow, count.** `verify_socialposts` 23 reads Home, a
post's page, the Gallery, a profile's grid and Settings, phone and desk,
light and dark, and holds the soft shadows at rest at none; it also
resolves every shadow `social.css` declares and lets only the two floating
rules be soft. A new surface gets an edge first; if it floats, it wears
`--float-drop`.

What sets a white card apart from the near-white page is its edge and that
one line (the "just a border" census, `verify_socialreposts` 13, counts the
line as the lift a soft shadow used to be).

## 30. Built: a wrong address is a kind page (Nov 21)

Owed from section 27's second part (the owner's "All yes" to the way
back's mock: "a kind page for a wrong address"). An address under the site
that nothing answers was the app's bare "Not Found": no bar, no way home,
nothing on it at all. It is the card a missing post has now (`lost.html`):
Blooby, "That page isn’t here", one line, **Back to Blooby**, and the bar.

- **A route of the site's own** (`/<path:rest>` under the site's prefix,
  every verb; `social.lost`, in `social/__init__.py`), not a handler on
  the app: whatever nothing else under the site's prefix answers lands
  there, so it is the site's request, with its person, its page's frame
  and its headers. A HOST THAT MOUNTS THE SITE SHOULD KNOW IT: every
  address under the prefix it gives the site is the site's to answer, and
  nothing outside that prefix is touched (the host keeps its own 404s and
  its own handler). The route reads nothing and does nothing.
- **A person going there gets the page; anything else gets what it got.**
  A browser's navigation says `text/html` by name, and gets the card
  (404). A script's fetch (`*/*`, JSON) and every other verb get the bare
  404, without the site's headers: word for word and header for header
  what an address outside the site gets.
- **A page the asker may not know is there is still not told from one that
  is not.** Invites and Your reports answer 404 to anyone but an admin.
  They are the same card now, with the same headers, as an address that
  was never one; and to a script the same bare answer (`_not_here`, the
  blueprint's one handler for a 404). `verify_socialauth` 6 lays the two
  side by side, a script's ask and a browser's.
- **What routing gives up for it:** an address the site has under another
  verb (a form's address gone to by hand, a page posted to) answered 405
  and answers 404 now, as a page that is not there. Gone to by a person,
  that is this card where it was a bare "Method Not Allowed".
- A view's own kind page (a post not there, nobody by that name) is as it
  was: those views answer for themselves.

`verify_socialposts` 21 holds the page (two rows: gone to, signed out and
signed in, a phone and a desk; and what a script reads).

## 31. Built: the person's tap stops at their name (Nov 21)

The owner: "on posts the name or icon should take you to profile but
anything on top right should open post. Right now profile tap extends past
name. It should stop at name so tap up there to right of name opens post."

Since "Easy to open" (Nov 12) the name's link on a card was a block as wide
as the card's whole top, 44px tall: 280px on a phone and 886 on a desk for
a name 73px wide. Everything to the right of a name went to the person.

- **The name's link is as wide as the longer of the person's two lines**,
  the name or the @handle, and no wider; 44px at the least for two short
  ones, and still 44px tall, reaching down under the second line.
- **The @handle is words, not a second link**, and lets a tap through to
  the name's link under it, as it always did. So that the link is wide
  enough to be under all of it, the card says the @handle a second time,
  unseen: on a card the name and what is under it are a grid
  (`.post-card .post-who`), its first column as wide as what it holds, and
  beside the name in that cell `::before` holds `data-at` in the @handle's
  size with no height, not shown and not read out.
- **What is left of the top is the card's own ground**, which opens the
  post (`posts.js`): right of the two lines, the far end of the top, and
  right of the time on the second line.
- Nothing moves: every box of a card's top is where it was, to the
  hundredth of a pixel, phone and desk, for a short name, a long @handle
  and a name too long for its line (which still ends in its three dots).

**Tried first and taken back the same day: a link of the @handle's own.**
A link has to be a finger tall. Above the @handle is the room right of the
name, which the owner asked to open the post; below it are the post's
words. Reaching down, the @handle's link took the top half of the words'
first line (9px of their 20) for the person's page. Where the @handle runs
on past a short name, the room right of the name and over the @handle goes
to the person instead: it is the person's own block.

A post's card and a comment's card both (`_post.html`). A post's own page
and a comment's own page are not cards, and are as they were: there the
whole top is the person's link still.

`verify_socialposts` 10 and 11 hold a post's card (the taps, pressed for
real, a phone and a desk; a name of two letters over a long @handle, and
one over the narrowest @handle there can be); `verify_socialreposts` 16 a
comment's card.

## 32. Built: a drawing's box is its own paper to its edge (Nov 21)

The owner, of a band of lilac between a post's drawing and its hairline:
"Look at the canvas border. Is that we are doing?" Then, of the mock "The
Drawing's Edge": "The drawings edge is A."

Skribl's in-post player draws a drawing a pixel or two inside its box, so
the box's own ground shows round the picture. That ground was the waiting
colour (`--draw-wait`): six or seven of a phone's pixels of lilac inside
the line, loud round a drawing on dark paper. It is the drawing's own now,
`--plate-ground` on the box's wrapper (`social.css`: `--bg-elev:
var(--plate-ground, var(--draw-wait))`), so the picture runs to its one
line. The waiting colour is left for a box whose drawing has not come, or
whose ground nobody can say.

Who tells a box its ground:

- **The site, where it made the page**: a post's card, a post's own page,
  a drawn comment's bubble, a comment's own page and its card (`_post.html`
  `own_ground`, `_gallery.html` `plate_ground`), from what Skribl says of
  the drawing (`describe_posts`: `ground`, "#rrggbb" or nothing).
- **The player, where the page was never told**: a draft in Make, a draft
  in the comment box, and How it works' three examples are drawings handed
  to the player as they are. `social.js` `SocialGround(wrap, player)`
  reads the ground the player paints (`ground()`, `inlineplayer.js`) and
  sets it on the wrapper, only as #rgb or #rrggbb (the rule of
  `validation._ground`: a drawing's own words never reach the page's CSS
  as anything but a colour), and takes it off again when a draft is
  removed.

`verify_socialreposts` 20 reads the paint in the five places the site
tells. `verify_composer` 4, `verify_socialcomments` 14 and
`verify_socialapp` 11 hold the three the player tells: no ground and the
waiting colour before a drawing is there, the player's own ground with it,
none again once a draft is removed. `verify_socialreposts` 13's "no dinge"
does not take a drawing's own paper for a placeholder.

## 33. Built: a tile for each drawing (Nov 21)

The owner, of the Gallery in light on their phone: "I like the colors that
make rows. Maybe they should be individual tiles, not rows." Then, of the
mock "Gallery Tiles" (now, A roomy, B snug): yes to A.

**The same colour, one tile under each drawing and its name**
(`.gal-grid > *::before`): `--row-band` as section 28 chose it (the page's
own colour stepped about one part in twelve, solid; `--row-band-sheet` on a
sheet's paper), `--tile-out` of it round the picture (6px), 8px under the
name, its corners the picture's own 14px plus that. Between two tiles 8px
of the page, across and down: the grid's gap is the tile's each side and
the page's 8 (`2 x --tile-out + 8` across, `--tile-out + 16` down). No
line, no blur. A last row that is not full is its tiles and nothing more;
it was a band right across.

MEASURED on a phone, 402 wide: a picture 175px (it was 179), a tile 187,
8px of page between two; the grid's gaps 20px across and 22px down (they
were 12 and 18). On a desk the pictures keep their 312px and their 20px
across; the rows sit 22px apart where they sat 26, so the page between two
tiles is 8px down as it is across. In Make's "Use one you made" the list
leaves 4px beside the grid, so there `--tile-out` is 4px and no tile is
cut square by the list's edge.

It is wherever the one grid is: the Gallery, a profile's Gallery and Drafts
tabs (your own, where each tile sits in a cell with its eye: the tile is
the cell's), the front door, and Make's list.

`verify_socialposts` 22 holds it, read off the paint: every cell's tile in
its token's colour, the page at each tile's rounded corner, between two
tiles, under one, beside the grid and where a short row has no cell. EACH
POINT IS READ TWICE, as painted and with the tiles' ground taken away,
since the page is not one flat colour (a glow lies over its top) and "the
page" has to be what is painted at that very point.

## 34. Built: the row's talk cloud answers (Nov 21)

The owner, of Bluesky's reply screen beside Blooby's comments: "When I
click the reply talky cloud on Bluesky I get this... Is that what we're
going for? Should it go to reply page?" Then yes to the mock's B ("The
Talk Cloud").

Under a comment the cloud meant "answer this"; under a post it meant "go
and look at the comments", and opened the box only when there were none to
go down to. It means one thing now.

- **On a post's own page** the cloud in the post's row is a button that
  opens what the answer bar's line opens (`_post.html` `post_row`, `say`;
  `comments.js`, THE ROW'S TALK CLOUD), with comments there or none: on a
  phone the sheet, "Say something to Ana", THE POST'S OWN WORDS under that
  in quotes as a reply shows a comment's (a post that is a drawing alone
  has none to show), and the page under it where it was; on a desk the box
  in the line's place. Signed out it raises "Say something?". Put away,
  focus goes back to the cloud that was pressed, on a phone and a desk.
  It is named for what it does: "Say something", or "3 comments · Say
  something".
- **On a card** (Home, a profile, a search, a bookmark; a comment's card
  too) the cloud is a link to the post with its box open, for somebody
  signed in (`#say`, which the page drops once it has opened the box);
  signed out it goes to the comments, to read (`#comments`).
- **Where nothing can be said** (comments closed, or not this person's to
  make) the page's cloud is still a link down to the comments.
- **The number beside it is kept** as comments come and go on the page
  (`comments.js` `rowSays`): it held the number the page came with until
  now, whatever was said or deleted since.

`verify_socialcomments` 34 (the cloud on a phone, a desk and signed out,
with a comment there and none; the card's link; the number), 30 and 32
(the sheet's quote), 11 (the cards' addresses); `verify_socialposts` 10
and 11; `verify_socialreposts` 16 (a comment's card).

## 35. Built: on a page of its own, the person's tap stops at their name too (Nov 21)

Section 31 stopped the tap at the name on a post's card. On a post's own
page and a comment's the whole block is one link, the name over the
@handle, and it ran on to the page's far side: MEASURED 310px on a phone
and 280 on a desk for a name 73px wide, so a finger that came down in the
empty room beside a name left the post for a profile. The owner's yes to
the last of the eight, Nov 21.

`.post-page > .post-head .post-who` takes its own width now (`flex: 0 1
auto`), 44px at the least: as wide as the longer of the name and the
@handle, and still a finger tall. What is left of the head does nothing.

`verify_socialcomments` 49 presses it for real, a phone and a desk, on four
pages (a name the longer, an @handle the longer, both short, a comment's
page): 12px past the link and at the page's far side stays on the page; on
the name opens the person's page.

## 36. Built: in dark the edge does the separating (Nov 21)

The owner, after the crisp build: "I feel like you may have overdone it
with the shadows and now it looks less crisp in areas"; then yes to step 3
of "The Little V": in dark, every edge about twice as clear, everywhere.

Dark's edge was 12% of the lilac over its card, set that faint while soft
shadows did the work; crisp took the shadows away and left dark flat.
`--card-edge` is 26% of the lilac over the card and `--card-line` 0.26 of
it now, in both copies of the dark ramp (light's is 34% of the accent and
has not moved). READ OFF THE PAINT, a post's card on Home at a phone's
three pixels to one: its edge stands 1.61 to 1 from the card (it was 1.23)
and 1.90 from the page (1.45); light's 1.56 and 1.47.

Everything that wears the tokens moves with them: a card, a comment's
bubble, the comment box, a panel, a tile's line, a quote's picture, a
thread's line, a toast, the list under an @. AND THE LINE BETWEEN TWO ROWS
OF ONE LIST (`.fp-row`, `.mn-row`): on the site that line wears
`--card-line`, as it does in light, so it is clearer in dark too. Skribl's
editors took the same step the same day (`styles.css` `--menu-card-line`,
`--menu-card-edge`, `--menu-paper-edge`); there the line between two rows
has a token of its own (`--menu-card-rule`) and stayed as it was.

`verify_socialposts` 17 holds the floor (1.4 to 1 from the card and from
the page, both themes); `verify_socialsettings` 8 holds the ramp's two
copies together, word for word.

## 37. Built: the bar stays at the screen's foot (Nov 21)

The owner, from the Home Screen app, with two pictures of Home: "When I
scroll the bottom menu scrolls too?", then "That's a big bug and messes up
other stuff like full screen play seems to be affected".

WHAT THE PICTURES SHOW. In both, the bar is whole and sits where the first
screenful of the page ends, to the pixel, riding the page; the strip at the
app's top edge (`social.css`, THE APP'S TOP EDGE) has gone with it.
That morning, on the same phone, both were in place. So it is everything
pinned to the screen at once, not the bar's own rule. `DECISIONS.md`, "The
moving bottom bar", has the measuring.

WHAT IT IS. An iPhone's own fault, reported by others for iOS 26 and again
for iOS 27's betas: after its keyboard has been up, the phone can go on
taking the foot of the screen for covered. The visual viewport then stays
shorter than the window, or offset in it, with no keyboard there, and
everything `position: fixed` is laid out that far from its edge and rides
the page until the app is closed and opened again. No rule of the
stylesheet can undo it, so the bar's own position is never to be "fixed"
for it.

WHAT THE SITE DOES (`social.js`, THE BAR STAYS AT THE SCREEN'S FOOT; every
page of the site carries it):

- IT WATCHES, AND ASKS THE PHONE TO MEASURE AGAIN. When the visual viewport
  is left short of the window or offset in it, with nothing being typed,
  the page scrolls one pixel and back (50 ms apart), which one person
  reports puts an iPhone's Home Screen app right. Only once the page has
  been at rest 150 ms; only where a finger works the screen and on a page
  that scrolls; never while words are typed (a text box, or the editor's
  frame, has the focus: the keyboard is really there), with the page
  pinched larger, or with a finger down; three times at the most for one
  stuck spell, a new spell when something loses focus, the page is shown
  again, the phone has come right in between, or it is stuck differently
  (short or offset by another amount: the report that this works asks once
  for each such shift). On a healthy page it does nothing.
- THE KEYBOARD IS PUT AWAY BEFORE THE APP CHANGES PAGE, since changing page
  with it up is one way a phone is reported left like this: as Post is
  pressed in the composer (`compose.js`; the sheet's foot follows the
  keyboard down while it posts, and a post that does not go keeps its
  words), as a form really goes (Edit profile's Save), and as the page
  goes. A search that stays on its page (the Gallery's) keeps its keyboard.
  `SocialViewport.drop` is the one way to say it.

WHAT IS NOT KNOWN. Which step set it off on the owner's phone; and whether
that phone listens to the asking. NOT SEEN ON AN IPHONE: this box has no
iPhone engine, so `verify_socialapp` 12 stands the fault in and holds what
the page does, each part shown red without it. THE SURE CURE, if the bar
rides the page again, is for the page to scroll inside the app's frame
(then nothing pinned depends on how the phone places it); that changes how
every screen scrolls, so it is the owner's to say and the full battery's to
hold. Skribl's own Gallery and Library, whose pages scroll under a header
that sticks, do not have the guard; the Pad and Flip do not scroll their
page on a phone.

## 38. Built: the chosen one in forced colours, and nothing the keyboard reaches under a bar (Nov 21)

Two of the colour audit's five fixes are the site's (`docs/COLOR-AUDIT.md`,
C and E). Bugs, so no mock; nothing changes for anybody who uses neither
setting nor a keyboard on a phone.

WHERE A TINT CANNOT SHOW, AN EDGE (C). A chosen thing on the site is a
tint behind it and violet words, by the owner's own choice ("one pill,
everywhere"), and the owner's rule beside it is "a ring only where a tint
cannot show". Forced colours (Windows' high contrast and its like)
replaces every background, so there the tint is not there at all: read off
the picture, the chosen option and the rest were painted alike. In that
mode alone, every option of the one pill (`.fo-seg`: Following | Everyone,
New | Hot; `.theme-switch`: Light | System | Dark, Who can draw back, the
notifications' choices) wears an outline, the chosen one the system's
Highlight, 3px, inside its box; the rules' tab you are on
(`.legal-nav a[aria-current]`) and the row a list has picked out
(`.mn-row[aria-selected]`) the same. A chosen one reached with the
keyboard keeps its focus ring OUTSIDE it, where the chosen edge would
otherwise paint over it. The editors' pill has worn this since it was made
(`styles.css`); the site's copy had none. `verify_socialsettings` 12 holds
it on Settings' switch, the Gallery's two pills and the rules' tabs, light
and dark: said by the browser and read off the paint (40 pixels or more of
the chosen one's box in a colour no other's holds), the ring outside, and
no outline on any of them outside the mode.

NOTHING THE KEYBOARD REACHES IS UNDER A BAR (E). A phone's bar is fixed to
the foot of the screen and a post's page stands its answer bar on it. The
page's last line clears both (`.main`'s padding), but a control that Tab
brings into view (a paired keyboard, Switch Control, a narrow window) was
put at the very foot of the screen, under them: focused, ringed and
unseen. On a post's page five stops in a row; in Settings, See reports and
both Sign out buttons. Under 900px the page's own scroller keeps the bars'
height clear when it brings anything into view (`scroll-padding-bottom` on
the root: the bar's 65px and the phone's own room at its foot; 125px where
a post's page has its answer bar, said again there because the scroller
cannot read what the body says). A desk has no bar at its foot and asks
nothing. `verify_socialsettings` 13 walks Settings with Tab from top to
foot, and `verify_socialcomments` 50 a post's page with ten comments, each
stop read at nine points of it: not one under either bar.

## 39. Built: "more contrast" answered, and a copy is its original (Nov 21)

Two of the colour audit's choices the owner said yes to that are the
site's (`docs/COLOR-AUDIT.md`, choices 5 and 6; `DECISIONS.md`, "The colour
audit's yes, built").

"MORE CONTRAST", ANSWERED. With a device asking for more contrast the site
changed not one pixel. Now each theme carries "-hc" values beside its ramp
(`--ink-2-hc`, `--card-edge-hc`, `--card-line-hc`, `--rule-hc`,
`--row-line-hc`, `--nav-line-hc`), and one `@media (prefers-contrast: more)`
block after both dark copies puts them over the names: the grey words a
step stronger, a card's edge 3 to 1 or more from the card and the page,
the thin lines twice as strong. Light, dark chosen and dark by the device
(nothing stamped) alike; nobody without the setting sees it.
`verify_socialsettings` 15.

A COPY IS ITS ORIGINAL. Where the site's token copies the editors' or the
Gallery's it says whose in a comment, and three had drifted: the thin rule,
the chosen pill's words in dark and the other pill's in light. They are
their originals' values again, and `verify_socialsettings` 14 holds all
ten copies to their originals as the pages resolve them, and the list to
the sheet's own comments: a new copy said in a comment and not held goes
red.

AND ONE SHARP PIXEL BETWEEN THE STEPS (choice 1, the site's and the
editors'): `--hair` has a step for each density between 1x, 2x and 3x, so
a line is one screen pixel on a Windows screen at 125 to 175% and on 2.625
and 2.75x phones. `verify_socialposts` 17.

## 40. Built: Pin this post (Nov 25)

Part two's item 9, its first piece (the owner's idea, Nov 23; the Pin
mock's A and A, the owner's "all yes", Nov 25; `DECISIONS.md`, "Pin this
post"). IN THE ⋯ OF YOUR OWN POSTS, after Bookmark: "Pin to your page",
its pin drawn in our pen, and "Unpin from your page" once it is the one;
none on anybody else's post, a comment or a drawing shown outside a post.
ONE AT A TIME: pinning another puts the first back in its place, and the
site's toast says so ("Pinned. It’s first on your page, and your other pin
is back in its place."), with Undo, which puts back what was. FIRST ON
YOUR POSTS TAB, with a small "Pinned" line where "You reposted" would be,
for you and for anybody who visits, signed in or not, by the tab's own
rules (a block either way, or anybody taken down, and it is not there; a
post taken down, only its author sees it, with its note); shown once, the
rest newest first under it. The tabs are unmoved and Home is unchanged.

DATA: `social_pins`, one row a person (unique on `person_id`, `post_id`
indexed), migration `a4d7e2b9c1f6` with its downgrade. The route
`/p/<id>/pin` (`pins.py`) takes `{pinned}` with the token and Origin, 120
an hour (`security.LIMITS`, "pin"), for somebody signed in and not taken
down, on a post of their own not taken down; a pin of your own is taken
away whatever became of the post. It answers `was`, the post pinned
before. DELETING IS REAL AND SAID IN CODE: a post goes with its pin
(`posts.drop_post`), and an account's pin, only ever on a post of theirs,
with its posts. `verify_socialprofile` 22 (with SQLite's cascade off, on a
copy), `verify_socialauth` 14 (the table and its indexes).

## 41. Built: Draw back, two hands, its first step (Nov 25)

The owner's "all yes" (Nov 25, about 5:05 AM) to the Two Hands mock: its
nine answers, A each (`DECISIONS.md`, "Draw back, two hands"), and its first
step, behind a switch only the owner can turn on.

THE SWITCH. `SKRIBL_SOCIAL_TWO_HANDS=1` in the site's settings (on the live
site, the service's environment on Render; `1`, `true`, `yes` or `on`).
Off, which is where it starts, every draw-back is joined as before and
nothing changes for anyone. On, a new draw-back is kept as two hands. What
was made while it was on stays two hands whichever way it is set later:
the switch says how a new draw-back is kept, never how one is read.

TWO HANDS (`drawback.py`, `posts.py`). His post's drawing is his strokes
alone, as he drew them, on her paper (her ground and her shape; no picture
and no music of his: they are hers). The post points to her drawing as it
was (`drawn_on_skribl_id`, the second answer). Beside it the site keeps, in
`social_two_hands`, the picture of both (the Pad's own card, her drawing
under his lines) and the line both make (Skribl's `line_of` the joined
drawing). His drawing rests on a picture of his lines alone (the Pad's
second card, `thumbnailOwn`).

WHAT PEOPLE SEE (`posts.hands_states`, per viewer, one read a page):
- her drawing shown to them: BOTH, as a draw-back has always looked and
  played (hers squeezed to three seconds, then his), from the site
  (`/hands/play/<view>/<skribl_id>`, the player's `api` seam), resting on
  the picture of both (`/hands/picture/<skribl_id>`); on its own page, the
  one pill under the drawing, Both · Ana’s · Theo’s, each view its own
  player at its own pace (`post.html`, `posts.js`);
- her drawing removed (she deleted it, or it or she was taken down): his
  strokes alone, from Skribl, "Ana’s drawing was removed" under them (her
  name while she is here to be named; else "The drawing it answered was
  removed");
- a block between her and the viewer, either way: his strokes alone, "The
  original isn’t shown to you".

NOT YET (the seventh answer: one original and one answer first): a
two-hands draw-back is not drawn back on (`undrawable` "hands"; no pen,
and both doors refuse). Draw-backs from before stay one joined drawing
(the eighth). Plays of Both, and of his alone, count a play of his drawing,
once a viewer a day, as Skribl's own player's fetch does (`hands_drawing`
calls `skribl.count_play`); hers alone counts nothing toward hers, as a
draw-back's play never did. A quote of a two-hands draw-back shows what
its card shows the viewer: the picture of both and the line the two make
together while her drawing is shown to them, his own drawing otherwise
(`reposts.Quoted._both`). Recolour while drawing back, for his own
strokes (the fifth answer), is
built: section 43. DELETING IS REAL AND SAID IN CODE: his post takes what
is kept beside it, and her post lets go of every draw-back on it, which
then shows its maker's strokes alone (`posts.drop_post_hands`).
`verify_socialdrawback` 15 (a second server with the switch on, on the
same database), `verify_hostseams` (`line_of`, `count_play`),
`verify_socialauth` 14.

## 42. Built: Flip's Draw back, page for page (Nov 25)

The owner's "all yes" (Nov 25, about 8:20 AM) to the Flip Draw Back mock:
five answers, A each (`DECISIONS.md`, "Flip's Draw back, mocked", and
"Flip's Draw back, page for page: built").

THE PEN on a Flip's card, after the heart, as on a drawing (`posts.cards`
`can_back`: a Flip whose `undrawable` is nothing, or "pages" from before).
It opens the composer and Flip over it (`compose.js` `pagesOf`, the editor
that matches the drawing), "Drawing back on Ana’s".

IN FLIP (Skribl's `lib/drawback.js`, its host `flip.js`): one empty page of
his for each of hers, in her order and at her timing (answer 1: her holds,
her pages per second); her shape, her paper and her picture (Flip's own
backdrop while drawing back, never posted as his); her page faint under the
page he is on (answer 5: her pages faint in the strip too), Theirs faint,
full and hidden as on the Pad, the pill folding into the drawing's corner at
the first stroke. What would add, move or delete a page or change her timing
says "Pages can’t be added, moved or deleted while drawing back." or "The
timing is Ana’s while drawing back.", and the eraser is off (answer 4). Fill
floods inside her lines. New Skribl starts his pages again on hers.

THE JOIN (`drawback.py` `_join_pages`; answer 2): each of her pages with his
on it, her strokes then his, at her speed, as one animation; her picture and
song on the first page. A page short, an eraser on any page, or a picture or
song of his are refused with why. Behind the owner's switch (section 41;
answer 3) his pages are kept alone, each on her page's paper at her timing,
pointing to hers (`_own_pages`), and Both, hers and his play from the site
(`_his_pages` lays her picture and song under his alone).

A PAGE THAT DRAWS ITSELF plays hers, then his (the owner's answer, Nov 25:
"draw-on pages play hers then his"): her strokes as she drew them, then his
a beat after her last point, at his own pace. Copy and Draw stay dimmed
while drawing back (the owner: "Keep Copy dimmed"; Draw is her timing).

NOT IN THE FIRST STEP: a Flip that loops, keeps a page under or plays to a
beat (`undrawable` says which; no pen). `verify_socialdrawback` 16.

## 43. Built: Recolor while drawing back (Nov 25)

The owner's "all yes" (Nov 25, about 11:20 AM) to the Recolor While Drawing
Back mock: four answers (`DECISIONS.md`, "Recolor while drawing back,
mocked", and "Recolor while drawing back: built"). Two Hands' fifth answer
("each person recolours only their own strokes"), on both editors.

IN THE EDITOR (Skribl's `lib/drawback.js` and `lib/recolor.js`, one each for
the Pad and Flip): Recolor works while drawing back, no longer dimmed. Her
lines lie on a layer of their own, so it finds only his. A tap (or a lifted
aim) that finds none of his but lands on one of hers says whose it is, in
the editor's own toast: "That line is Ana’s. Recolor changes yours." ("That
line is in the original. Recolor changes your new lines." on one's own
drawing; nothing while hers are hidden). The lens lays her layer in, faint
as the drawing shows it, and lights only his. On Flip, the page he is on.

ON THE SITE (`drawback.py`): a drawing with recolours can be drawn back on
(`drawable` no longer says "recolors"), and an answer can carry its own. The
join keeps each hand's recolour moments to its own lines (`_moments`): hers
as she made them; his moved past hers (his line `g` after her groups, his
count `n` after her points, his gesture `k` after her last, since moments
that share a `k` are one). Played, her lines draw in and take their colours
where she gave them, then his do the same. Two hands keep his as he made
them in his own drawing (`own`), and Both moves them as the join does. A
post that said "recolors" keeps its pen (`posts.cards` `can_back`); the
composer's reading agrees (`compose.js` `drawableHere`), and its word for a
refused recolour goes. `verify_socialdrawback` 17, 4 and 12.

## 44. Built: Drawn letters, the server (Nov 26)

The owner's yes (Nov 26, about 6:50 AM: "I like cal's (your) choices", A for
all six; `DECISIONS.md`, "Drawn letters, mocked" and "Drawn letters: the
owner's yes"), and their two answers the same morning: a push for a new
letter, with its own switch in Settings, on by default; and a written-back
letter replays theirs in three seconds first (Draw back's way), then yours
at your pace. The first of four parts: the server. Writing one in the Pad,
the pages and the docs follow.

    /letters                                POST: send ({"to": a handle, "payload"}),
                                            or write back ({"written_on": a letter, "payload"})
    /letters/<public_id>/write-back         GET: for the composer, the letter to lay under
                                            the pen ({payload, first, own, to})
    /letters/<public_id>/open               POST: the recipient's page started playing it
    /letters/<public_id>/take-back          POST: its sender, until it is opened
    /letters/<public_id>/delete             POST: gone from your side; from both, it goes
    /letters/@<handle>                      GET: the two of you (the pages, part three;
                                            until then, their page)

WHO CAN WRITE (`letters.pair_ok`): two people who follow each other, and
nobody across a block; neither taken down. Writing back is writing, under
the same rule. Nobody by that name, yourself, and somebody you may not write
to are all said the same ("not_friends").

A LETTER IS A ROW OF ITS OWN (`social_letters`), never a post: Home and the
Posts tab list post rows. Its drawing is Skribl's, made with the site's own
visibility, "letter", titled "A letter". THE HOST'S POLICY (`app.py`, beside
the block rule; `social.letter_readable`) lets its two read it, on their
side and with no block between them, and an admin once it is reported to
them; nobody else. THE STATE IS HELD (Skribl's new seam,
`set_visibility_values(..., held=...)`, `docs/INTEGRATION.md`): Skribl's own
posting API refuses it, and no author can PATCH a letter into anything else
or another drawing into a letter, so a written-back letter, which holds the
other person's strokes, can't be made public. Never listed: Skribl's
listings show public drawings (an author's own: public, unlisted, private),
and the site's pages list post rows.

WRITTEN BACK ON, Draw back's way (`drawback.join`, from the letter as Skribl
stores it): theirs first, squeezed to three seconds when longer, then yours
at your own pace, on their paper. A letter is one whole drawing, so a sheet
written back on several times plays in order. `hand_at_ms` keeps where the
new hand starts (the mark on the player's line). Not on another shape, not
with an eraser, and only by the one it came to.

NO PHOTOS, NO MUSIC, NO FLIP YET (choice 6; Flip letters are next): refused
at Send with their word (`letter_unsupported`, why: photo, music, pages).

OPENED by a POST from the recipient's page, never on a GET. TAKE BACK, its
sender's until it is opened: the letter and its drawing go. DELETE from your
side; once both have, it goes. REPORT (`/report`, kind "letter"): its
recipient's alone; the admins' queue shows its picture; taken down, it is
withheld and leaves the recipient's side. DELETING AN ACCOUNT takes every
letter it sent or received, with their drawings (`letters.drop_person_letters`).

A NUDGE for a new letter (`push.letter_row`): "Ana sent you a letter" (or
"Ana wrote back"), "Tap to open it.", opening the two of you; under its own
switch, Letters, in Settings, on for every device, new or not (the
migration's default). The number on the icon counts letters waiting too.
Letters are not Activity's: the envelope gets its own dot (`letters.dot`).

The migration `d3a8f1c6e2b4` adds the table, the device's switch, and
"letter" to the reports' kinds. `verify_socialletters.py` holds what is
built (every row shown red first), `verify_hostseams.py` the held seam,
`verify_socialpush.py` the switch, `verify_socialauth.py` the chain. The
Pad and Flip: nothing of theirs yet.

## 45. Built: Drawn letters, written in the Pad (Nov 26)

The second of the four parts (section 44 is the server). A letter is written
in the Pad, opened the way Draw back opens it, over the page you are on:

    SocialLetters.write({ to: handle, first: name, from })     fresh paper, to them
    SocialLetters.writeBack({ id: a letter, first, from })     theirs faint under the pen

(`social/static/letters.js`, the overlay `#letterPad` and its words in
`_compose.html`, on every page of somebody signed in.) Part three puts
these behind Write on a friend's page, and Write back and New letter on the
two of you.

IN THE PAD (Skribl's new `composehost.say`, `docs/INTEGRATION.md` "Say what
you are making"; `editor_compose.js`, shared by the Pad and Flip): its
button and its sheet's say **Send**; its pill says **A letter** to Ana · only
the two of you see it (writing back, Draw back's own pill says **Writing
back** to Ana · only the two of you see it, her drawing faint under the pen,
and folds into Theirs at the first stroke). On fresh paper the pill stays
while it is clear of the drawing, and goes at the first stroke where it
lies over it. The picture and music drawer and the door to Flip are dimmed
and say why when tapped: "Letters don’t carry photos or music yet." and
"Letters are drawn in the Pad for now." Writing back, the eraser is aside
too, as in Draw back.

SEND, WITH NO SHEET BETWEEN: the Pad's own sheet ("Viewers start at", the
author's pick of speed) ends in Send, and what it hands back goes straight
to `/letters`; the page goes to the two of you. A letter has no typed words.
NOTHING IS LOST: a send that does not go says why in the site's toast
("Letters go between two people who follow each other.", "Letters don’t
carry photos yet. Take the photo out, then Send.", ...), and Write again
opens the Pad with the drawing.

"ONLY THE TWO OF YOU SEE IT", not the mock's "only she sees it": the site
keeps nobody's pronouns, so it does not guess one, and the sender sees a
letter too. The Letters page's own line says the same.

`verify_socialletters` 13 and 14 hold it, each row shown red first. Flip:
Skribl's part serves both editors already; a Flip letter is next, on the
list.

## 46. Built: Drawn letters, the pages (Nov 26)

The third of the four parts (sections 44 and 45: the server, the Pad), the
mock's choices 3, 4 and 5 as the owner said yes to them.

    /letters                     Letters: Activity's own rows, a sheet each, newest first
    /letters/write               Write: the people you may write to (letters.friends)
    /letters/@<handle>           The two of you: every sheet between you, newest first

WRITE on a friend's page, beside Following and in its dress, only where you
follow each other (`profiles.py` can_write, `letters.pair_ok`). It opens
the Pad (part two). Write at the top of Letters opens the list of people you
may write to; one who follows you one way is not on it.

THE ENVELOPE beside the bell at the top of a phone's Home, Gallery and
Search, and LETTERS in a desk's rail under Activity, each with the bell's
own dot while a letter waits unopened (`letters.dot_for_request`, once a
request). Letters are not Activity's; Activity's dot is untouched.

LETTERS' ROWS are Activity's (`.act-row`, its 52px picture, its dot). A new
letter comes SEALED: a drawn envelope where its picture would be (the
brand's line, a wax dot in the new dot's colour, on the paper a drawing
waits on), and "It draws itself when you open it". Yours not opened yet say
so; one written back on is inside the sheet written on it, never a row of
its own. Under the list, once: "Only the two of you ever see a letter."

THE TWO OF YOU: a sheet each, who wrote it and when, its drawing in Skribl's
own player (its line, its speed, full screen), the mark where the last hand
starts (the player's own `marks`, one dot), and for a letter written back
on, whose hands in order ("Theo’s, then yours"). A NEW ONE DRAWS ITSELF the
first time (never under Reduce Motion: a tap plays it) and rests; Watch
again is the player's own. It is OPENED when it starts playing, by the
page's POST. WRITE BACK and NEW LETTER under the newest sheet alone, where
you may write: one pair on the page. Each sheet's ⋯: Take back (yours, not
opened yet) or Delete from your letters; Report this letter (one that came
to you: "Reporting shares this letter with the people who run this site");
Block. Taken back or deleted, the sheet folds away where it was. Behind a
block, or for nobody by that name, the kind page for a wrong address.

ACCOUNT DELETION's page says letters go too. HOW IT WORKS asks "Draw someone
a letter" (Write, on a friend's page: only the two of you see it), opening
Letters (`verify_socialapp` holds its rows; reading a drawing's words and signing
yours since Dec 29, section 163).

NOT BUILT, AND SAID: the mock's desk board put the list and the letter side
by side, three columns; here a desk shows Letters and the two of you as two
pages, each in the rail's layout. Day headings ("Today") are not drawn: each
sheet says its own time. (BUILT Dec 18, from 1200px wide: section 135.)

`verify_socialletters` 15 holds it (each row shown red first). Not tested
here: WebKit, SF, Segoe UI.

## 47. Built: Enamel tiles (Nov 26)

The owner, Nov 26, about 10 AM, with a friend's CSS ("Blooby Gallery --
Enamel Card CSS Tokens"): "My friend thought the gallery cards would look
good with these colors. Can you mock them? In light and dark?" Mocked (the
artifact "Enamel Tiles"): now, A as sent, B Cal's. The owner, about 10:30
AM: "Yes to B, with their lavender edge."

THE TILE under each drawing of a grid and its name (section 33's) is
enamel: white porcelain in light (#ffffff, 1.06:1 from the page), obsidian
in dark (#171723, 1.06:1), the same on a sheet's paper (Make's "Use one
you made": 1.12:1 from its lilac); flat, no gradient. ITS EDGE, their
lavender, drawn inside it as their border was: #dfdcf0 in light; in dark
their 10% lavender-white made solid as it looks over the tile (#2b2b39),
with their line of light under it along the top (#3d3d4b) and their dark
line along the foot (#08080c). No shadow round a tile, at rest or under a
mouse: their hover's lift and soft shadow, their gradient and their page
colour were A's, and are not built.

ONE LINE THAT IS NOT ONE SCREEN PIXEL. Every outline on the site is one
screen pixel (THE EDGES, Nov 15). The mock drew B's edge 1px, three screen
pixels on a 3x phone, and that is what the owner said yes to; at one screen
pixel the dark edge and its line of light all but go. So `--tile-line` is
1px, said in the stylesheet, and one token takes it to one screen pixel if
the owner would rather.

TOKENS (`social.css`): `--row-band` and `--row-band-sheet` (the tile, both
names kept), `--tile-line`, `--tile-edge`, `--tile-lip`, `--tile-foot`. FOR
"MORE CONTRAST" the edge takes a card's firm line (`--card-line-hc`).
WHEREVER THE ONE GRID IS: the Gallery, a profile's Gallery and Drafts, the
front door's six, Make's list. The picture keeps its own lilac edge. The Pad
and Flip: not theirs. `verify_socialposts` 22 holds it (read off the paint;
the edge and the dark lines where they are painted; each row shown red by
breaking its part).

## 48. Built: The tile answers a mouse (Nov 26)

The owner, Nov 26, after the bento mock (a friend's second file, whose card
answered a mouse): "Yes to the mock", then "All yes" to the Tile Hover mock
(the artifact "Tile Hover"): A, without the grow.

ON A DESK (`(hover: hover) and (pointer: fine)`), the tile under the mouse
(section 47's) takes the site's own hover line for its edge, the one a face
tile and Make's door wear under a mouse: `--btn2-line`, over the tile
#d2c7ff in light (1.57:1 from it) and #50477b in dark (2.14:1). It fades in
over 0.18s and out as the mouse leaves. Nothing else changes: the drawing,
its name and its counts stay still, the tile does not grow, nothing soft
appears. A phone has no hover, and the rule cannot reach one.

TOKEN (`social.css`): `--tile-hover`, the site's hover line; FOR "MORE
CONTRAST" the accent itself (`--brand`), so the edge under a mouse is never
fainter than the firm line the setting gives the tile at rest. WHEREVER THE
ONE GRID IS on a desk: the Gallery, a profile's, the front door's six, Make's
list. The Pad and Flip: not theirs. `verify_socialposts` 22 holds it (the
edge as painted, light and dark, the tile beside it unchanged, no grow, no
blur, a touch phone unchanged) and `verify_socialsettings` 15 the "more
contrast" line; each shown red by breaking its part.

## 49. Built: Make's editor fills the window (Nov 26)

The owner, Nov 26, with pictures of the Pad from Make on their desk, its drawer
opened below: "don't you think the window that opens should be
full-screen...?", then "All yes" to the Room for the Drawer mock.

ON A DESK THE EDITOR IS THE WHOLE WINDOW (`social.css` .facepad-sheet): the Pad
or Flip over Make, over a post's box, your face's and a letter's, as it has
always been on a phone, rising from below; its x takes you back. It was a box
over the scrim, 1120px by 840 at most, and there the Pad's drawing grew too
wide for a drawer to sit beside it (707px on a 1366x768 desk): the drawer
opened below with half the drawing scrolled out of view. Skribl's side of the
same "All yes" (a drawing that makes a little room, Flip's strip under the
drawer) is `lib/drawers.js`, held by `verify_drawerside`; this side by
`verify_composer`.

## 50. Built: The tiles' edge, crisp (Nov 26)

The owner, Nov 26 evening, on a Windows desk: "On the desktop the top edge of the
gallery chips does not look good (dark is worse). It's not crisp at all." Then
"All yes on A" to the Crisp Tile Edge mock.

WHY IT WAS SOFT: a Windows screen is usually scaled, 125% or 150%. The tile's
edge (section 47) was 1px, as the enamel mock drew it: at 150% a screen pixel and
a half, smeared across two; and in dark the line of light under it blurred into a
grey band at the top. Every other line on the site is one screen pixel (THE
EDGES, Nov 15), which is why only the tiles looked soft.

THE EDGE, CRISP (`social.css`): `--tile-line` is whole screen pixels, as near 1px
as each density allows (one pixel at 1x, 1.25x and 1.5x; two from 1.75x to 2.5x;
three from 2.625x), by the same density steps as `--hair`; on a phone (3x) it is
the 1px it was. The line of light and the dark foot are gone: in dark the tile
is its edge alone, as in light. The hover's line (section 48) is the same width.
`verify_socialposts` 22 holds it (the edge read where it is painted and nothing
under or over it; the line at seven densities a whole number of pixels), each
row shown red by breaking its part.

## 51. Built: Comments as drawn balloons, a drawing linked under its words (Nov 27)

The owner, Nov 27: "Comments doesn't look very good. What could we do?"
Mocked three quiet ways, then "Not sure what looks best. Let's try something
else. What looks artistic but organized and clear": Comments, Drawn
(https://claude.ai/artifact/Cfbq7jru7F8R66Tcyp77FG), where D drew each
comment as a speech balloon in ink. "The drawn balloons looks cool but with
image needs to look more connected. It seems kinda separate now. Mock some
alternatives": Balloons, Connected
(https://claude.ai/artifact/1WbYpAdHajckp6wEgPxTiC), the drawing inside the
balloon, linked to it, or tucked behind it. "I like the linked look. What
will that affect?": Linked Balloons
(https://claude.ai/artifact/Lsz19uWdrG6rhiwMJgy5Up), as it would be built,
with the owner's own row under each comment beside the mock's quieter one,
and a drawing posted with no words. The owner: "All yes (my row)".

WHAT IT IS (`social.css`, THE BALLOON; `_comments.html`, comment and
art_box):

- **Every comment is a balloon drawn in ink**: the card, its line in
  `--balloon-ink` (the mock's ink as it looked on the card, made solid:
  7.6:1 on the light page, 7.3:1 on the dark one), and a tail at the face
  (its tip 25px down). No lift: a drawn line needs no shadow. The line lies
  outside the balloon where the edge was, so nothing in it moved. The tail
  is a small drawing in the balloon (`_comments.html`), its line the
  balloon's own width at every density, leaving the straight edge below
  the corner and running back into it (Nov 27: drawn as masks, its line was
  1.5px where the balloon's is 1.67 at 3x, and its top met the corner where
  it still curves; the owner circled both ends: "so it looks uniform and
  connected").
- **The line is whole screen pixels** (`--balloon-line`, section 50's rule):
  the mock's 1.5px rounded to the screen's own pixels at each density, two
  at 1x to 1.5x, three at 1.75x to 2.25x, four from 2.5x, five at 3x.
- **A drawing and words are two balloons, linked**: the words' balloon, and
  13px under it the drawing's own, the drawing on 7px of the card, 18px
  round, joined by a neck 18px wide, 22px in from the left, its strokes
  curving into both lines. The drawing keeps Nov 19's sizes (no taller than
  the post's drawing until it plays, then its room) and its glide; its
  balloon is the drawing and its 7px, so it grows with it.
- **A drawing with no words** sits in the one balloon under the name, on
  the same 7px.
- **The row under each comment is the owner's** (Nov 17 and 18: Reply's
  cloud and its count, Repost, the heart, ⋯; the icons alone on a phone).
  The mock's quieter row would have taken those back.
- **Windows' High Contrast** draws each balloon as an outline in the mode's
  ink; the tail and the neck step aside.

WHAT DID NOT CHANGE: the comment you opened, on its own page (its band, not
a balloon: section 18's "I don't want to make another bubble"), a comment's
card out in the world (a repost or a quote of it), the comment box, the
answer bar, Pad and Flip (comments are the site's), Letters and posts.

`verify_socialcomments` holds it (38: the balloon's card, line and tail, and
its line in whole screen pixels at seven densities; 15: the drawing in its
own balloon at rest, the balloon growing with it on every frame, and the neck
and the tail as painted on a phone at 3x and a desk at 2x, light and dark;
45: a drawing alone or linked, in every list), and `verify_socialposts` 23
(a balloon is its drawn line alone; a drawing in a balloon its edge alone).

## 52. Built: The Home Screen app's page scrolls in its own frame (Nov 27)

The owner, from the Home Screen app: "The bottom menu bar is moving again. We
fixed it, but it's back". The same iOS 26 fault as Nov 21 (DECISIONS, "The
moving bottom bar"): after the keyboard has been up the phone can stop moving
what is pinned to the screen as the page scrolls, and the bar rides the feed.
The page's asking the phone to measure again (section 12 of
`verify_socialapp`) did not hold, and the owner said yes to the sure cure.

IN THE APP ALONE (`html.is-app`, `splash-boot.js`): the page never scrolls;
the body does, a frame the screen's height (`social.css`, THE APP'S FRAME).
`window.SocialScroll` (`social.js`) answers where the page is, the frame's
place in the app and the window's in a tab, for every script that reads or
moves it. Back puts you where you were (the frame's place is kept for each
address); Home tapped on Home glides to the top, in place of the tap on the
phone's clock, which an iPhone does only for a page that scrolls itself. The
page behind the editor is held by overflow in the frame. A browser tab is as
it was. `verify_socialapp` 16 and `verify_socialprofile` 21 hold it. Not
testable here: whether iOS's fault is gone, which the owner's phone says.

## 53. Built: See all, the page of every draw-back (Nov 27)

The owner, Nov 27, asked how many draw-backs one drawing can have. Any
number; a post's page showed the newest twelve (`posts.BACKS`), and the rest
could not be reached from it (each was still on its maker's page and in the
feed). Its label counted the twelve too: that was a bug, fixed first
(#1133). Then the Every draw-back mock (A, a "See all" tile at the strip's
end; B, more in the row; C, "See all" by the count), and the owner: "C".

- **See all, on the label's line.** Past the strip's twelve, "See all" at
  the end of the line that says "20 draw-backs", the way Apple's own apps
  label a row: the small violet words, the label's size and weight on its
  baseline, 44px to a finger, described by the label for a screen reader.
  The strip sits where it did. Twelve or fewer, nothing changes.
- **The page of every draw-back** (`/p/<id>/draw-backs`,
  `drawbacks.html`): "Draw-backs" at the top, its arrow back to the post (a
  desk shows the heading instead, as every page there does); one line, "20
  draw-backs on Mira’s drawing, newest first"; the strip's tiles in a grid,
  two across on a phone and four on a desk, each opening its own page;
  twenty-four at a time (`posts.ALL_BACKS`, the Gallery's page), then Load
  more in place (`/p/<id>/draw-backs/more?before=`, the next tiles
  and the next cursor), the new tiles fading in.
- **The strip's rules, on the page too** (`posts.backs_on`, one query for
  both): nobody a block hides either way, nothing taken down. On her own
  post the ones she hid are there, faded, each with its eye, and the line
  under the count says how many ("1 hidden from your post"); nobody else
  has an eye. The page is as gone as the post to anybody the post is gone
  to.
- **One tile for both** (`_backs.html`): the strip's and the page's are the
  same markup, so they cannot drift.
- **Her eye keeps the true count**: a tap is one fewer seen and one more
  hidden, from what the page said. Until now the strip recounted its own
  tiles, which past twelve is not every draw-back (found building this).

`verify_socialdrawback` 6 holds it: See all's place, size, ink and line, and
none on the cat's three; the page for Theo, a desk, nobody signed in and
Ana; her eye's count on the strip and on the page; Load more past
twenty-four; a block, a post that is not there, a cursor that is not one.

## 54. Built: A drawing's family, one step at a time (Nov 27)

The owner, Nov 27: "What about drawbacks on drawbacks on drawbacks etc? The
family tree thing?" Draw-backs on draw-backs already worked (each is a post
with its own strip), but only one step of a family showed. The family mock
offered G (the page of every draw-back in sections by generation), S (one
step: a count where there is more, and a line that says where a draw-back
came from) and T (a tree down the page). Cal's pick, S, and the owner: "Yes
on S"; then "Make sure all of this makes simple visual sense", and its
clearer look and line.

- **A count beside the name.** A tile whose draw-back has draw-backs of its
  own says how many at the end of who drew back, as the row under every post
  says it: its pen and the number in the row's ink (not the violet that
  says "tap me"), never on the drawing (the eye's rule); "Theo, 3 draw-backs
  on it" to a screen reader. On the page of every draw-back and on a post's
  strip alike: one tile (`_backs.html`), the card's own count.
- **The line says where the family started.** On a draw-back's own page,
  when the one it answers is itself a draw-back, the line under its maker's
  name ends with the family's first drawing: "Drew back on Theo’s · started
  with Mira’s", whom they answered first and then where it began, each name
  a link to its post. The family is walked one step up at a time from
  there (Theo's page says what his answered). A family that runs through a
  drawing this viewer cannot see (taken down, or a block either way) says
  nothing of where it started, and never names a later one as its start. A
  card in a list keeps the short line. (`posts.started_with`.)

Nothing else changes: no new page and no new buttons. Pad and Flip: not
touched. `verify_socialdrawback` 6 holds it: a family five generations
deep, and two through Lea, whom Theo blocked.

## 55. Built: Comment balloons drawn by hand (Nov 28)

The owner, Nov 28, with a comic balloon turned on its side: "show me a couple
different speech bubbles ... I like that it looks a little comic bookish ...
Start the bubble in the middle of the avatar circle. Right now it starts
closer to the bottom." The Speech Bubbles mock offered B (inked, a weighted
line), A (comic, a lilac offset) and C (hand-drawn); the owner: "I like C. It
looks imperfect like I want", and "make sure the lines on the speech bubble
are not perfectly straight".

- **One line, drawn by hand.** Every comment's balloon is one closed line,
  2px of `--balloon-ink` round `--card`: the balloon, its tail, and for a
  drawing with words the neck and the drawing's own balloon, so nothing can
  come apart from anything (`comments.js`, THE BALLOON, DRAWN BY HAND; an
  SVG behind the comment, `.cm-hand`). Each side wavers a little (under half
  a pixel, in long waves), never ruler-straight; the comment's id is the
  seed, so a comment is drawn the same every time and differently from the
  next. Corners 24px round (they were 18).
- **The tail at the middle of the face.** Its point is at the face's middle,
  2.5px short of it, and a face and its balloon are 20px apart (they were
  12), so the tail is long enough to read as one.
- **It follows the drawing.** Drawn again whenever its boxes change size (a
  drawing growing to its room as it plays, words wrapping): each side's
  waver is measured from its fixed end, so a balloon that grows stretches
  and never shimmers, and fades to nothing where it meets a corner, the tail
  or the neck.
- **Until it is drawn**, or with no script, the balloon is its CSS line,
  24px round, with its still tail at the face's middle. High Contrast shows
  an outline, as before.

The thread's line moves with the balloons (`left: -39px`). Pad and Flip: not
touched; comments are the site's. `verify_socialcomments` 51 holds it.

## 56. Built: One look for a quote, and a small face by the name (Nov 28)

The owner, Nov 28, with a quote post on its own page and on Home: "They are 2
diff looks for same post. Sits in lavender on white card on home and sits in
white circle on bg in post page. Shouldn't post page look the same as
timeline?" The One Quote Look mock offered A (the well on the post's page
too) and B (the whole post in Home's card on its own page); the owner: "I like
a. Also think you should put a small user avatar next to the person being
reposted too."

- **One look.** On its post's own page a quote is the well it is inside a
  post's card on Home: a clear lilac with no line round it (`--quote-page`,
  #e8e3fb light, #201b3c dark), as far from the page (1.15:1) as Home's well
  is from its card (1.16:1 light, 1.15:1 dark). Its words read 14.4:1 (the
  name) and 6.05:1 (the @handle and when) in light, 14.5:1 and 8.83:1 in
  dark. Make's preview of a quote, on the sheet's own paper, stays a card.
- **A small face by the name.** The quoted person's face, 22px, before their
  name, its middle level with the name's line (`_gallery.html` `quote_card`,
  a Gallery tile's size). Before they have drawn one, their initial in its
  circle; in a well that circle is a deeper lilac (`--quote-face`, #d9cfff;
  the tint in dark), because the tint is the page's well's own lilac (1.02:1)
  and left the letter floating. It stands as far from the wells (1.27:1 on
  Home's, 1.17:1 on the page's) as the tint does from a card and the page.

If posts become sheets (the owner asked, Nov 28: "how would this change if
we do away with cards and go to the sheets with handsaws lines separating
posts?"; not decided), no card is round a post anywhere, every quote stands
on the page, and this well is its one look, Home included.

Pad and Flip: not touched; quotes are the site's. `verify_socialreposts` 11
holds it, and 13's census holds the page's well to a clear lilac.

## 57. Built: Bluesky's columns on every card (Nov 28)

The owner, Nov 28, with a Bluesky quote post: "Should we indent also? Like
Bluesky?" Indent the Quote? offered keeping the card as it was, B (the quote
alone in to the name) and C (Bluesky's columns); the owner: "I like Bluesky
columns", and of the faces, "Leave the avatars the size they are."

- **Two columns on a card.** The face has a column of its own, and
  everything under the head starts where the name does (`--post-col`: the
  face's 44 and the 12 beside it): the words, the drawing, a quote, a
  taken-down note, and the row, whose first icon stays on the words' line.
  A comment card's way to it was already there.
- **Two refinements, the owner's "Yes" the same day.** A reposted or pinned
  line's mark sits just before its words, 6px from them, as Bluesky's does
  (it was over the face's middle), its words in the column. And a card's row
  spreads across the column, its parts at least 6px apart and the ⋯ at the
  column's end, as Bluesky's row does: on an ordinary card that is where
  14px apart put them, and three counts in the hundreds still fit their own
  buttons in a phone's 300px (at 14px apart they ran 12px past them).
- **Everywhere a card is:** Home, a person's page, Search, Bookmarks.
- **A post's own page keeps its full width**, as Bluesky's own post page
  does.
- **The faces stay their size:** 44 on a card, 48 on a post's page, 22 in a
  quote.

On a phone a card's drawing is 280px wide where it was 336 (the column's
56px); its height follows its own shape. Pad and Flip: not touched; cards
are the site's. `verify_socialposts` 24 holds it.

## 58. Built: Sheets everywhere (Nov 28)

The owner, Nov 28: "Mock sheets (without cards again) in all contexts". After
the Sheets Everywhere mock, on the columns as built (Home's Following and
Everyone, a person's page, Likes, Bookmarks, beside a post's page and a
comment's page): "The sheets look right plus it looks great with the hand
drawn lines separators".

- **No card round a post** in a feed: Home, a person's Posts, Likes and
  Bookmarks. A post sits on the page as on its own page: no ground, edge,
  shadow or corner. The columns stay; a phone's drawing is 314px wide where
  a card's was 280.
- **A pen line drawn by hand between two posts**, in Skribl's violet
  (`--sheet-line`: 60% of it on the light page, 90% on the dark), one of three
  wavers taken in turn so two neighbours never match. No script draws it (a
  mask on the next post's `::before`), so it is there however the posts came.
  High Contrast draws it in the system's text colour. The mock drew each line
  in its drawing's colour; the site knows a drawing's paper but not its ink,
  so it is one violet.
- **A quote is the page's well everywhere** (`--quote-page`); the well made
  for a card (`--quote-well`) has gone.
- **A drawing is dressed as on its post's own page**: its edge and, in light,
  its one line of shade. The small draw-back face's ring is the page's.

Pad and Flip: not touched. `verify_socialposts` 25 holds it.

## 59. Built: something broke, a kind page (Nov 28)

The first of the Bluesky diagnostic's fixes (the owner's "yes to
everything" but what we do better and what to leave, Nov 28). A view of
the site's own that raised was Flask's bare "Internal Server Error": no
bar, no way back, as a wrong address was before section 30. It is the
kind card now (`broke.html`): Blooby, "Something broke on our side",
"That one’s on us, not you. Try again in a moment.", **Try again** (the
same address once more) and Back to Blooby, with the bar.

- **The blueprint's own handler for a 500** (`_broke`, `social/__init__.py`),
  beside the 404's: only the site's own views, never the host's or
  Skribl's. Flask has logged the error before it runs; it rolls back
  whatever the request had begun, then draws the card. A page that cannot
  be drawn leaves as the bare 500.
- **A person going there gets the page; a script's fetch gets the bare
  500**, as with a 404, so each page's own words for a failure still say it.
- The small kind card (`_kind.html`) draws **Try again** where it is asked
  for (`again`), first and filled, and Back to Blooby beside it plain.

`verify_social` 10 holds it (a browser's ask and a script's, plainly and
after a refused write; the rollback itself is not pinned, since signed
out the page reads nothing from the database).

**And a report picks nothing for you.** Every report sheet (a person's, a
post's, a comment's, a letter's, and Skribl's own Gallery's) opened with
its first reason ticked, so a quick Send filed "Spam". None is ticked now;
Send with none says "Pick a reason first." and files nothing, as the
Gallery's own sheet already did. `verify_socialsafety` 1 reads every sheet
as drawn (a letter's template as source) and a person's empty Send;
`verify_socialposts` 5, `verify_socialcomments` 8 and `verify_socialletters`
15 a post's, a comment's and a letter's.

## 60. Built: nothing is lost while you write, and a retry posts once (Nov 28)

The Bluesky diagnostic's first finding (the owner's "yes", Nov 28). What
Make holds lived only in the open page: a reload, a closed tab, or an
iPhone putting the Home Screen app away, and the words and the drawing
were gone.

- **Kept on the device, for this person** (`compose.js`, KEPT): the words,
  the drawing Add brought (and which editor made it) or an older one, who
  can draw back, what is quoted, what is drawn back on. In IndexedDB
  (`blooby-compose`), keyed by the person's public id (`data-keep` on the
  sheet), each time it changes and at once as the page goes. The next page
  puts it back unseen, so the next Make opens on it, as Cancel always did
  within one page; Edit drawing hands the drawing to the editor that made it
  (Skribl's `lib/composehost.js` says which: `editor()`). Posted, or emptied,
  it is forgotten; kept a fortnight. Where storage is refused the sheet
  works as it did.
- **A retry posts once**: the composer names each post before sending it
  (`key`, 16 random bytes, kept with the rest), and `post_new` answers a key
  it has seen from this person with the post it made (`again`), making
  nothing. `social_posts.client_key`, unique per person (migration
  `c9e2a7f41d08`).
- **Counted as the server counts**: no `maxlength` cutting a long paste
  short; the count is the server's (NFC, spaces tidied, a code point a
  character, so an emoji is one), "10 over" past the limit, and Post says it
  is a little long.

Its two "not yet"s are done (section 147): a draw-back kept through a reload
has theirs under the pen again; and nothing kept is put away by something else
begun, so there is nothing to ask ("Keep or discard?", the diagnostic's next
item, was to be mocked, and is not needed).

`verify_composer` 12 holds it, and `verify_keepdrawing`.

## 61. Built: whose drawing it is, to a screen reader (Nov 28)

From the Bluesky diagnostic (the owner's "yes", Nov 28). Every drawing on
the site reached a screen reader as "Play this Skribl" (with "drawn in" on
a card): never whose it was. Each player's button now names it: "Play
Tess’s drawing", "Play Tess’s Flip", on a post's card and its own page, a
two-hands draw-back's views (hers, his), a comment's drawing; a letter's,
"Play Ana’s letter" or "Play your letter". It reads "Pause …" while it
plays, and the line's "drawn in" or pages are added after, as before.

- **Skribl's player takes the words** (`skribl_inline(..., label=)`); none
  says "Play this Skribl", so a standalone Skribl and every other host are
  as they were.
- **The site's words** (`_post.html` `play_label`): the maker's first name,
  and Flip for a Flip. Not "on a photo": Skribl's `on_photo` also counted
  the picture the Pad began on then, so it could not say that truly (it can
  since Jan 1).
- **Still to come, mocked first:** the artist's own line in Make ("Say what
  you drew"), heard after the name.

`verify_socialposts` 26 (a drawing and a Flip, on Home and on the post's
page), `verify_socialcomments` 15 (a comment's drawing) and
`verify_socialletters` 15 (theirs and yours) hold it.

## 62. Built: the site's toast on every page (Nov 28)

`window.SocialToast` and its markup lived with the mutes (`mutes.js`,
`_mute.html`), so a post's See all, Activity, and any page where Make sends
a letter (the Gallery, Search, Settings) had no toast: what they asked for
never rose. Now `base.html` draws it once on every page and `social.js`
runs it (rise, fall, its place clear of what is pressed fast, seven seconds
for an Undo); `mutes.js` keeps the mute's own addresses and words and says
a mute through it. `verify_socialmute` 16 holds it.

## 63. Built: Watch (Nov 28)

The owner's "all yes" to the Watch mock (B, quiet; wait at the end; in from
Home and the Gallery; the speed's defaults). From the Bluesky diagnostic:
Bluesky's full-screen video feed, remade for replays.

    /watch                 Home's Following or Everyone (?show=, else your
                           pick), its posts with a drawing, one a screen;
                           ?start=<post> opens on that post, Home's after it
                           (watch.py)
    /watch/more            the next of them, {html, next}

- **Each slide is the post's own card** (`_watch_cards.html`, posts.cards),
  laid over the screen (social.css, WATCH): the drawing in the middle as big
  as fits in its own shape, whose it is and the words at the bottom left, the
  row a column at the right (beside the column on a desk), the player's line
  at the foot. So the heart, comments, Draw back, the ⋯ and every sheet are
  the site's own; Make (the composer) is on the page, for Draw back. The
  site's top and bar step aside (body.watching); the page has its own way
  back (`.top-back`: where you were) and the Following | Everyone pill.
- **One at a time** (`watch.js`): slides the height of the screen, snapped;
  a swipe is one drawing; on a desk ↑ ↓ and the arrow keys, Space pauses.
  The one in view plays from its start; the one left pauses. More come as
  the end nears; a page of Home with no drawing is read past.
- **Quiet**: two seconds into playing all but the line steps back; a tap or
  a moving mouse brings it back. Reduce Motion: nothing steps back.
- **A tap opens nothing** (until Nov 29; now Home's taps, section 71):
  anywhere that is not a link or a button paused or played (heard on the
  window, before posts.js's card-opening click).
- **The end waits**: the drawing's own Watch again and Draw back (as on a
  post's page), and "Swipe up for the next" ("↓ for the next" on a desk).
- **The speed**: the artist's pick; a drawing that plays over a minute with
  no pick, Fit; a speed the viewer picks stays for the rest of this Watch.
- **The way in**: a Watch chip at the end of Home's Following | Everyone, and
  beside the Gallery's title (Everyone), signed in. Signed out, Watch is Home.
  And from any post's full screen, signed in: a swipe up (or ↓) carries on
  into Watch, opening on that post (the post's `full_meta` gives Skribl's
  full screen a `next`: lib/postfull.js, docs/INTEGRATION.md).

Pad and Flip: shared player, nothing changes in either editor; a Flip plays
page for page.

`verify_socialposts` 27 holds it.

**Laid out on a phone's own screen (Nov 28, the owner's iPhone).** The
slide is a grid: the drawing's room ends where the column's top stops, plus
8px, so the column is always under the drawing; whose it is, the words (two
lines at most) and the line stand on one another at the foot, beside the
column. `verify_socialposts` 28 reads it on the iPhone's own safe areas.

## 64. Built: Quiet this post (Nov 28)

The owner's "all yes" to Talking, mocked (Bluesky's Mute thread, remade).

    /p/<id>/quiet   POST {quiet}: you stop hearing about a post, or hear
                    about it again ({ok, quiet})

- **In every post's ⋯**, yours and anybody's you can see: "Quiet this post",
  and under it "Its comments and draw-backs stop reaching your Activity.
  Nobody is told."; once quiet, "Hear about this post again". The sheet goes
  down and the site's toast says "Quiet. You won’t hear about this post."
  with Undo (posts.js, as Pin).
- **What goes quiet** (activity.listing and dot, and so the nudges, which are
  Activity's own rows): the post's comments and replies, its draw-backs,
  likes, reposts and quotes, and the mentions of you in it or its comments.
  Nobody is muted, nobody is told; the post itself is as it was.
- **One row a person a post** (`social_quiet_posts`, migration
  `e1b7c4d92a60`), deleted in code with the post (drop_post_quiet) or the
  account (drop_person_quiet). A limit, "quiet", as Pin's.

`verify_socialactivity` 13 holds it.

## 65. Built: Who can quote, Take my drawing out, New posts start as (Nov 28)

The owner's "all yes" to Talking, mocked (Bluesky's quote controls and
detach, remade as Her say's second pill).

    /p/<id>/quote-by   POST {by}: who can quote her post ("everyone",
                       "follow", "nobody"), hers alone ({ok, by})
    /p/<id>/detach     POST {out}: on a quote of her post, her drawing taken
                       out of it (true) or put back (false) ({ok, out})
    /you/new-posts     POST {which, by}: what a new post of hers starts as,
                       "drawback" or "quote" ({ok, which, by})

- **Who can quote** is a card of its own in her own post's ⋯, under who can
  draw back: the same pill, its line under it ("Nobody else can quote this.
  The quotes it has stay."). A tap is kept at once. Closed to someone, a
  quote of it is refused (403 `quote_closed`, the composer saying "Its artist
  has kept quotes to fewer people."), its small card is not given, and Quote
  is not offered in their repost sheet; a repost is as ever. One rule with
  draw-backs' (posts.open_to; its maker always can).
- **Take my drawing out** is a row in her ⋯ on someone's quote of her post.
  The quote keeps its words; where her post was, "The drawing was taken out
  by its artist."; it counts no more on her post (reposts.stats). The toast
  says so, with Undo; then the row says "Put my drawing back". The quote's
  maker is not told.
- **New posts start as**, in Settings: the two pills, who can draw back and
  who can quote, kept with the account. The composer starts there (its
  `data-who-start`); a post whose request says nothing takes the person's
  own (post_new), and every new post takes their quote setting.
- **The columns** (migration `f3d8a6b20c15`): `social_posts.quote_by`,
  `social_posts.quote_detached_at`, `social_people.new_drawback_by`,
  `social_people.new_quote_by`, all empty to begin with, which is how every
  post and person was. The two defaults ride on the request's snapshot of
  the person (security._Snapshot). The downgrade takes the names' index off
  and puts it back around its table rebuild (SQLite cannot carry an index on
  an expression through one).

`verify_socialreposts` 22 and 23 hold it.

## 66. Built: Hide a comment (Nov 28)

The owner's "all yes" to Talking, mocked: draw-backs' eye, for a comment.

    /c/<id>/hide   POST {hidden}: somebody's comment or reply on your own
                   post or drawing out of it, or back ({ok, hidden})

- **In the comment's ⋯**, on your own post, on somebody else's comment:
  "Hide from my post", its line under it ("Only you and they will see it.
  Nobody is told."), at the end of the first card; Remove stays, under it.
  Hidden, the row says "Show on my post".
- **A tap**: the sheet goes down, the comment folds to one quiet line ("A
  comment you hid. Show", "A reply you hid."), its room gliding shut as a
  muted one's opens (comments.js hideFold, show() backwards); the site's
  toast says "Hidden from your post. Nobody is told." with Undo.
- **Who sees it**: its owner (folded; Show opens it, as a muted one's) and
  its author (as ever). For everybody else it leaves the post's list and
  its count, with every reply under it, and its own page is gone
  (comments._shown, _one_shown, chain_shown: the one rule beside blocks and
  takedowns). Nothing is deleted; nobody is told. Activity follows it: a
  hidden reply written to you, or a mention of you in a hidden comment, is
  no row of yours.
- **The column** (migration `a7c3e9d15b42`): `social_comments.owner_hidden_at`.

`verify_socialcomments` 52 holds it.

## 67. Built: New drawings, and Home tapped at the top (Nov 28)

The owner's "All yes" to the mock of new drawings (A, the pill with their
faces; "posts" when one of them is words alone; Home tapped at the top
looks; the same in a browser tab). From the Bluesky diagnostic, its 15 and
16.

    /home/new      GET ?show&since: what Home's Following or Everyone has
                   above the card its page began with (`since`, the token
                   the feed carries in data-feed-top): {n, words, faces,
                   top, more}, and with &cards=1 their cards (html), for
                   the tap (follows.home_new)

- **When it asks** (`follows.js`): once a minute while Home is in front,
  and the moment you come back to it (not twice in 15 seconds); never while
  it is in the background.
- **The pill**: over the feed's column, 12px under the top (sticky, in a
  box of no height, so nothing under your finger moves): the faces of who
  drew them or reposted them, up to three, newest first, each once, and
  "2 new drawings" ("1 new post" when one of them is words alone). White on
  the action purple in the action's own enamel (--fill-drop), 44px tall.
  It glides down as it fades in; under Reduce Motion it fades.
- **A tap** glides you to the top, and the new cards' room opens over the
  feed as they fade in; under Reduce Motion you are put there and they fade
  in at their own height. An older card of a post now at the top goes (one
  card a post). More than a page of them: Home afresh.
- **What counts is the top of the feed.** On Following, the people you
  follow: a new post of somebody else's joins everybody else's, under
  "caught up", where Home would put it. Never your own posts or reposts: a
  tap brings in what the pill counted. Blocks, mutes, takedowns and one card
  a post are Home's own (home_items).
- **Home tapped at the top** (`social.js` homeToTop, through
  `window.SocialHomeNew`): in the Home Screen app and now in a browser tab
  too, where it reloaded the page, Home tapped on Home glides to the top;
  at the top it looks. The site's toast says "Looking for new drawings…",
  then they come in, or it says "You're up to date." Off Home's feed, Home
  in a tab is a link, as it was.
- **Light by itself** (main red after #1159): the minute's ask reads
  Home's page and nothing more. It renders no card and writes no row (no
  limit: it is a read, as Load more is); the cards come with the tap,
  asked for while the page glides up.

Pad and Flip: not touched.

`verify_socialposts` 29 holds it.

## 68. Built: The artist's answers first (Nov 28)

The owner's "All yes" to the mock's B (Bluesky's order), with "Artist" by
the artist's name, and on your own post newest first, as ever.

- **The comments on a post come in parts** (`comments._parts`), each
  newest first: the artist's own comments and every conversation the
  artist answered in, at any depth; then the people you follow; then
  everybody else. Signed out, the artist's, then everybody's. Load
  more carries on part after part (its cursor says which).
- **Under each comment the artist's answer is the reply followed**
  (`_chains`): the artist's reply, else the one the artist answered under,
  else the oldest, as before. Its other replies are in its count and on its
  own page: nothing is hidden.
- **On a comment's own page** the artist's replies come first among its
  replies, then the ones the artist answered, then the rest, oldest first
  (`replies_of`).
- **"Artist"** beside the artist's name in their own post's comments and
  replies (`_comments.html`): small violet words on lilac (--accent-ink on
  --btn2-bg, 13px, 600; 6.49:1 light, 6.87:1 dark), on the name's own line.
- **On your own post nothing moves**: newest first, the oldest reply
  followed, so what is new to answer comes first.

The same on a drawing shown outside a post. Pad and Flip: not touched.

`verify_socialcomments` 53 holds it.

## 69. Watch is called Flows (Nov 28)

The owner, the night it shipped: "Let's call the watch, reel, shorts thing
we're doing.. call it flows I think that sounds cool".

    /bloobtoob             the page (section 63's /watch; /flows until Dec 21)
    /bloobtoob/more        its next page
    /watch                 a link from before: Flows, its ?show and ?start
                           kept; /watch/more answers as before

- **Every word a person reads says Flows**: the chip at the end of Home's
  Following | Everyone and beside the Gallery's title (the play mark and
  "Flows", 95px where "Watch" was 99, in this box's fonts), the page's own
  name ("Flows · Blooby", its heading Flows), and its pill "Show posts
  from", Home's own words.
- **Watch is the drawing's own again**: "Watch again" at a replay's end and
  the Pad's Watch are unchanged, so the word means one thing.
- **The code keeps the word it was built under** (watch.py, watch.js,
  watch.html, `.wt-*`, `body.watching`, the endpoints `social.watch` and
  `social.watch_more`).

Pad and Flip: not touched.

`verify_socialposts` 27 holds it.

## 70. One book of words, one report sheet (Nov 28)

The Bluesky diagnostic's plumbing (the owner's "yes, quietly"): no visible
change; nothing drifts.

- **One book of words** (`social/words.py`, `SITE_WORDS`): the site's words
  said in more than one place, each written once: `network` ("That didn’t
  reach us. Check your connection and try again.", 17 copies in 14 files
  before), `failed`, `reported`, `pick` and `sending`. A template says one as
  `{{ site_words.network }}` (an app-wide template global, so a macro
  imported without its page's context has it too); a script reads it from
  the page, where a template wrote it (a feature's hidden `.words` list, or
  an attribute: Settings' `data-np-say` carries `data-network`). A new word
  said in a second place goes into the book.
- **One report sheet** (`_report.html`, `report_sheet`): a post's, a
  comment's, a person's and a letter's, each a call with its own title,
  lede, reasons and the attributes its script finds it by. They were four
  copies of the same sheet.

The site's pages render the same characters as before (38 pages, signed in
and out, compared before and after).

`verify_surfaces` (the shared words and the one report sheet, in the source)
and `verify_socialreposts` 23 (Settings saying the book's words) hold it.

## 71. Built: Flows opens the post, as Home's cards do (Nov 29)

The owner, on their phone: "There's no way to click to post view.
Intuitively I click the empty space below the drawing but that pauses or
plays drawing." Of the way-in mock (A, Home's taps; B, an Open post
button): "All yes".

- **Home's taps** (`watch.js`): the drawing (the player's box) pauses and
  plays; anywhere else on the slide that isn't a link or a button opens the
  post. On the card that is posts.js's own opening (social.css, EASY TO
  OPEN; verify_socialposts 11): a drag or a selection opens nothing, and
  ⌘ or Ctrl opens a tab. Beside the card (a desk's room either side of its
  760px), watch.js hands the card the same click, so the same rule opens it,
  and a pointer says so there as on the card.
- **Quiet first**: once everything but the line has stepped back, the first
  tap off the drawing only brings it all back (it keeps playing, and goes
  quiet again two seconds on); what was there to tap couldn't be seen.
  Reduce Motion never goes quiet, so there is no first tap to spend.
- **The address says which drawing** (`?start=`, Flows' own way in): written
  in place as each drawing comes into view, so Back from the post (or a
  face, or the comments), or a reload, opens Flows on the same drawing.

`verify_socialposts` 27 holds it: quiet, a touch off the drawing only
brings things back; quiet, a touch on the drawing pauses and brings them
back; then a touch under it opens the post and Back lands on it, the
address saying which; on a desk the room beside the card opens it, with a
pointer. Each shown red by its own break.

## 72. Built: the first steps (Nov 29)

The review of Nov 29 ("Does Blooby still feel right?") found the first
minute the weak spot: someone who had just joined landed on everyone's posts
with no hello, an empty face and five empty tabs. Of the first-steps mock
(A, three short screens after joining; B, a card on Home): "All yes".

- **`/first`** (`social/first.py`, `first.html`, `first.js`):
  joining lands here, once (`accounts.py`, join's `go`). Three screens, each
  one thing to do with a drawing in it; the site's top and bar step aside
  (`body.stepping`), as Flows' do; dots say which step (the one you're on a
  filled pill, the rest rings in the violet ink). Not now (or Next) on each,
  Back on the second and third; a step glides out to one side and the next
  in from the other, in place under Reduce Motion; focus goes to each step's
  title. Each step is its own address (`?step=`), so the links work without
  the script and Back and Forward walk the steps.
- **Hi <name>.** "Start with your face. Just a few lines will do." The face
  sheet's own doors (`_face.html`, now shared with your page: the doors, the
  Pad over the page, the sheet and its words), the first one big. A face
  kept goes on to step 2 (`face_overlays`' `then`, `profile.js`); Trace a
  photo and Use one you made work from doors outside the sheet. Skipped once
  you have a face.
- **Watch three artists.** "Every drawing here draws itself. Follow anyone
  you like, and their drawings fill your Home." The month's most drawn-back
  artists (draw-backs made in the last 30 days, counted by whose drawing
  they answered, none on their own), most first, then whoever drew most this
  month, then whoever drew last, nine at most; three of the nine picked by
  the newcomer's own id, a different three for each and the same on a
  reload. Never the newcomer, Blooby, anybody taken down or blocked either
  way; each with their own drawing most drawn back on (not a draw-back or a
  quote, nothing taken down or hidden from the Gallery), in Skribl's player
  without its line, playing one after another from the top; Follow is the
  site's own. Skipped when there is nobody to show.
- **Say hi to Blooby.** "Draw back on his card. It plays his drawing, then
  yours: that's how people talk here." His card plays; Draw back is the
  site's own pen on it (`posts.js`, `compose.js`), and the hello posted goes
  on to the end (`data-compose-then`). "Your hello goes on his card, with
  everyone's."
- **Blooby's own account** (`first.blooby`): the site makes it the first time
  it is needed, on any site Skribl runs as: handle `blooby` (reserved,
  `accounts.RESERVED`), no passkey, his line, and one post, `hiblooby`, his
  card: the Pad drawing How it works plays, in the site's own copy
  (`social/static/brand/blooby-card.json`: the site reads its own files, never
  Skribl's; the waving Flip has a loop, and Draw back doesn't take a loop
  yet), resting
  on the card the Pad paints when it posts, painted by the Pad itself
  (`social/static/brand/blooby-card.jpg`, made by
  `harness/tools/make_blooby_card.py`), since nothing on the server paints
  one. His face is the Home Screen icon (`_post.html` `face`, his page).
- **The end**, posted or Not now: Home (`?note=welcome`), which says
  "Welcome to Blooby." once in the site's toast (`social.js`,
  `[data-toast-now]`), the note then dropped from the address.

`harness/verify_socialfirst.py` holds it through the demo's own server.

## 73. Built: Draw-backs on Home: the answers line and Moving (Nov 29)

The owner, Nov 29: a person should know a drawing has draw-backs right away,
more should feel like more, and it rewards both the artist and the people who
answered. Of the four ideas mocked on the real Home
(https://claude.ai/artifact/3KQuuptzLCGN3TmRo54JMn), the owner chose 2, the
answers peeking, and 8, Moving; the round-two mock
(https://claude.ai/artifact/WQhdZHaWVFHvnvYo2o5YjE) holds the places after Home.

- **The answers line** (`_post.html` `answers_line`, `posts.answers_of`,
  `social.css`): under a drawing that has draw-backs, one link a finger's
  height to the post's page of every draw-back (`/p/<id>/draw-backs`). Its
  newest three as small tiles, each what that person added cut close, and who
  drew back, two people named: "Theo drew back", "Mira and Theo drew back",
  "Juno, Mira and Theo drew back", then "Cyd, Juno and 46 others drew back";
  the viewer's own is "You". Read by the count's own rules (`drawbacks()`:
  nothing taken down, nothing its maker hid from her post, nobody across a
  block), so the words and the number agree. Signed out too. Not on a post's
  own page (its strip says it). In Flows too, under a slide's words (section
  74).
- **The tile** (`AnswerTile`, `social_answer_tiles`): the editors make it as
  they post a draw-back (`lib/postedcard.js` `tile`, one function for the Pad
  and Flip: their own lines on the paper, the ink being whatever is unlike the
  drawing's commonest colour, cut to a 4:3 box with room, 160 by 120, a few
  KB where a card is twenty), sent as `thumbnailTile`, dropped from every
  stored drawing and kept beside the draw-back, whichever way it is kept.
  Served at `/p/<id>/tile` by the preview's rules (anybody: kept and
  asked again with an ETag; only its maker: kept by nobody; across a block or
  taken down: not found, never a 304). A draw-back from an editor before one
  shows whole, cut out of its card as a Gallery tile is (`plate_frame`, on the
  original's shape, which a draw-back always keeps).
- **Moving** (`posts.moving_page`, Home's pill, `feed.html`, `follows.js`):
  Following | Everyone | Moving. The posts drawn back on most in the past seven
  days, most first, a tie to the newer draw-back; nothing with none; counted by
  the same rules; Home's own for the posts (nobody hidden or muted, nothing
  taken down). One page of at most sixty, so a ranked list never repeats or
  skips at a seam. One quiet line over it, "What people drew back on most
  this week."; empty, "Nothing’s been drawn back on this week yet." and no line
  over nothing. The pick is kept as Following's and Everyone's are; Flows
  plays it and its own pill says so; nothing comes in above it (no "new
  drawings" on an order). On a phone the three beside Flows fit with 2px to
  spare in this box's face; where a face is wider (CI's DejaVu Sans ran 26px
  over) or a page is zoomed, the pill gives way inside itself (`.wt-row >
  .fo-seg`: each option gives up its own side room, its word whole and
  centred), Flows keeps its size, and the page is never wider than the phone.

Checks: `verify_previewcache` 8 (the tile kept and served, each part shown
red alone), `verify_socialdrawback` 18 (the line) and its 4 and 16 (the Pad's
and Flip's tiles, cut close, through the real editors), `verify_socialfollow`
16 (Moving, and the row on a phone read in both faces: the page never wider
than the phone, each word with 8px or more a side, nothing giving way where
the pill's own width fits) and 7 (the pill's three).

Decided and next, each on its own: the Gallery's one slider of four
(Following | Everyone | Hot | Moving) and the pen with its count by each
tile's name; Activity's milestones for the artist at 5, 10, 25, 50 and 100; a
person's page, New | Moving, its owner's setting (All time to start) and a
visitor's All time | This week (mocked first). Flows' answers line, "Yes, as
shown", is built: section 74.

## 74. Built: the answers line in Flows (Nov 29)

The owner's "Yes, as shown" to the round-two mock: a slide carries the same
answers line as Home's card (section 73), under its words, over the player's
line, in the words' column (`watch._drawn` keeps it; social.css, WATCH, "THE
ANSWERS LINE ON A SLIDE"). The drawing's room gives up the line's 52px (its
44px, the 6px over it, 2px to spare):

- On a phone, where the screen's width sets a drawing's size, it keeps its
  size and its middle is 26px higher.
- On a desk, where the height does, it is a little smaller (733 by 550 became
  664 by 498).
- "Swipe up for the next" rises with the name, and quiet takes the line with
  the words. A slide with no draw-backs is as it was.

Which slide carries it is read by the stylesheet (`:has(> .db-peek)`), so
`watch.js` is unchanged.

Checks: `verify_socialdrawback` 18, in Flows: the line in Home's words and none
on a slide without; under the words and over the player's line, in their
column; a slide read as painted (as `verify_socialposts` 28 reads one) on a
touch phone with the iPhone's safe areas and without, and on a desk: nothing
over anything, nothing past the home bar, the page no wider than the phone;
the drawing's size and its 26px; the hint over the name; quiet. Each shown red
with its part broken.

## 75. Built: Activity's milestones for the artist (Nov 29)

The owner's "Milestones for the artist" at "5, 10, 25, 50, 100" (round two of
knowing a drawing has draw-backs): when a drawing of yours reaches one,
Activity says "Your drawing has been drawn back on 25 times" (`activity.py`
`_milestones`, `MILESTONES`; `activity.html` `row`). In the faces' place, the
pen in a lilac disc the size of a face (`.db-mile`); the drawing's words and
picture; it opens the drawing's page of every draw-back; its time is the
arrival of the draw-back that made it.

- Counted by the number's own rules, you the one looking (`posts.drawbacks`):
  a takedown, Her say or a block undoes a milestone as it lowers the number.
- Worked out from what happened, as Activity's other rows are: no table.
- A post you quieted says nothing of it; a mute leaves it, as it leaves every
  number.
- Never a nudge and never on the icon's number (`push.switches_of`,
  `QUIET_KINDS`): the draw-back that made it nudges already.

Checks: `verify_socialdrawback` 19 (the rows, their times, the number's
rules, never a nudge, the disc's contrast), each shown red with its part
broken.

## 76. Built: the Gallery's one slider of four, and the pen by each tile's name (Nov 29)

The owner's round-two picks for the Gallery: "One slider of four" and "The
pen and its count by the name". One slider says who and in what order at once,
Following | Everyone | Hot | Moving (`gallery.PICKS`, `pick_of`;
`_follow.html` `gallery_pill`; `explore.js`). Signed out it is Everyone | Hot |
Moving, there being nobody to follow (Cal's default; the owner's "default
yes", Nov 30). The address keeps `show` and `sort`, so an old link still
lands, and Following with Hot is Hot, which is everyone's.

- Moving is Home's own count, one function for both (`posts.moving_counts`),
  read inside the Gallery's own rules (nothing hidden from the Gallery, nobody
  hidden or muted, the search): the drawings drawn back on most this week, one
  page of at most sixty, as on Home. A drawing shown outside a post has no
  draw-backs to count.
- Each tile ends its line with the pen and its count (`_gallery.html`,
  `.gal-by .db-n`), after the hearts and comments where there are some,
  nothing at none, by the number's own rules (`posts.drawbacks`); its link
  says it too (", 48 draw-backs"). A person's Gallery tab draws the same
  tiles, so the count shows there too.
- An empty Moving says Home's words: "Nothing’s been drawn back on this week
  yet."
- On a phone the slider fits with every word at its full 14px a side, in this
  box's face and in CI's; where a face is wider still or the page zoomed in,
  it gives way inside itself, as Home's does (`.gal-pills > .fo-seg`).

Checks: `verify_socialdrawback` 20 (the slider signed in and out, the
addresses, Moving's order by the number's rules, the tiles' pen and words,
Her say, the tap and a reload, the fit in both faces), each shown red with
its part broken; `verify_social` 5, `verify_socialposts` 13 and 20 and
`verify_socialsearch` read the one slider.

## 77. Built: Moving on a person's page, and "Moving on your page" (Nov 30)

The owner's round-two "New | Moving over their posts", with the window the
page's owner picks and a visitor can switch, built as the mock's B (the
owner's "default yes", Nov 30). Over a person's posts, the one pill twice:
New | Moving and, with Moving picked, All time | This week beside it
(`_follow.html` `person_sorts`; `profiles.sorted_as`; `tabs.js`).

    /@<handle>?sort=moving&over=week   her page on Moving, this week (each
                       word it does not know left at New, and her own pick)
    /you/moving-over   POST {over}: what somebody who picks Moving on her
                       page sees first, "all" or "week" ({ok, over})

- Moving is their own posts drawn back on most, most first, nothing with
  none (`posts.person_moving_page`), counted by the number's own rules
  through Home's count (`posts.moving_counts`, now with a window or none):
  All time counts every draw-back, This week the past seven days, as Home's.
  One page of at most sixty. Never the pin (New's) nor a repost (somebody
  else's drawing).
- What shows first is the page owner's pick, Settings' "Moving on your page"
  after "New posts start as" (`Person.moving_over`, `posts.moving_over`,
  `you.js`), All time until they pick; its line says it ("When somebody picks
  Moving on your page, they see all time first. They can switch."). Whoever
  looks can switch, signed out too; the address says it
  (`?sort=moving&over=week`), so a reload or a shared link opens on it.
- The switch is Home's: the pill glides, the posts fade out, change while
  they can't be seen and fade back; the page doesn't scroll. With New the
  window stands there unseen, so nothing moves when it fades in
  (`.prof-over.is-off`).
- Moving with nothing says so in Home's words: "Nothing of Oli’s has been
  drawn back on yet." (this week: "…on this week yet."; your own: "Nothing of
  yours…").
- On a phone both pills fit one line in this box's face and in CI's; a pill
  alone on a line too narrow gives way inside itself, as Home's does.

Checks: `verify_socialdrawback` 21 (the pills on every page and signed out,
Moving's order all time and this week, the empty words, Settings and its
tap kept, a refusal put back, the switch read on every frame, the fit in
both faces), each shown red with its part broken.

## 78. Built: a post's draw-backs row, back and on with a mouse (Nov 30)

The owner on a desk: "the drawbacks scroll with finger, but no way on with a
mouse?" Their "yes" to A: with a mouse, back and on at the end of the
draw-backs' title line, after See all where it is (post.html, social.css
`.row-arrows`, social.js), off the drawings.

- The title's line is one line now, with or without See all, and gone with
  the label (every draw-back hidden from her own post), the notes under it
  where they were.
- The pair: the second button's lilac disc and edge, 36px to see and 44 to a
  pointer, the way back's chevron and its mirror (`_icons.html` `forth`).
  Each is shown only where there is more that way; a click glides the row by
  its whole tiles to a tile's start (Reduce Motion: put there); the arrow gone
  with its way's end hands the keyboard's focus to the other.
- With a mouse the line is 36px from the first paint, so nothing moves when
  an arrow comes; with a finger or on a phone there are none, and the line is
  the label's own height, as before.
- How it works' row of examples needs none: its three fit a desk.

Checks: `verify_socialdrawback` 22 (the pair on the line, centred, named,
44px; the glide and its rest; the keyboard to the end; none with a finger;
the line kept with nothing to scroll; the label gone), each shown red with
its part broken.

## 79. Built: plays in the Gallery's chip (Nov 30)

The owner, of the Gallery on a desk: "where do I see the play count? ... how
will we show play count in gallery?" From the mock's three ways (A in the
tile's line, B in the chip on every tab, C on Hot alone), their "I like this
above" to B, "no need for reposts", and "yes to both" to the two choices B
raised (gallery.tiles, `_gallery.html` gallery_tile, social.css `.gal-dur`,
social.js).

- A tile's chip says its time and then its plays, "▸ 15 sec · 1.2k plays",
  on every tab: the drawing's whole count in a post's own words
  (posts.plays_text: 1 play, 312 plays, 1.2k plays), nothing at none, the
  number its own page and Home's cards say. On Hot too, where the order is
  this week's plays. Its link says the plays to a screen reader, after the
  time.
- Where the one-line chip is wider than the picture leaves it (its width
  less 8px each side), the plays go under the time in the same chip, snug to
  its words, 39px tall (`data-fold="two"`). social.js reads it in whatever
  face the device draws: before a tile's first frame, as the window changes,
  once the fonts are in. A chip with plays is not painted until it is read,
  so it never jumps from one shape to the other. On the owner's phone that
  is the longest pieces with many plays; on a smaller phone, sooner; on a
  desk, never.
- Everywhere the tiles are: the Gallery's four tabs, a person's Gallery tab,
  the first visit's six, Search, and Make's "Use one you made".
- Reposts are not on the tiles: they are counted on Home's cards and a
  post's own page, beside the comments and hearts.
- Mended on the way: on a 320px phone the Gallery's slider of four gives way
  inside itself, never the page (it was held at its words' width and pushed
  the page 7px past the screen); each word whole and centred.

Checks: `verify_socialposts` 31 (the words and the label; one line where it
fits, the dot with 4px each side; the fold by the rule at 402 and 320 and as
the window changes; none on a desk; no frame in the other shape on a first
load; a tile a page adds read before its first frame; the whole count on
Hot; 4.5:1; the same number on a person's Gallery tab and the post's page),
and `verify_socialdrawback` 20's row at 320, each shown red with its part
broken.

## 80. Built: pictures that come fast (Dec 1)

The owner, of Home and the Gallery on their phone: "it takes a long time
already for the front page to load because all the drawings take forever to
load. right now I have a bunch of big files and none of them show", with a
screenshot of big Flips' tiles in their ground colour, then "Some eventually
show. Make good decisions and follow through." Every picture on the site is
a drawing's picture from Skribl (a tile, a card at rest, a face, a drawn
comment's still, an Activity row), and each was read out of the whole
drawing, so the biggest drawings' pictures were the slowest: 0.73 to 0.85 s
each on the live site, and Home asks for 54 at once.

- Skribl keeps each drawing's two pictures in a row of their own
  (`skribl_post_pictures`, `skribl/pictures.py`), written as it is posted
  and deleted with it; a drawing from before is copied the first time
  somebody who may see it asks, so there is nothing to run on Render. Read
  alone, a picture no longer waits on the size of its drawing (on
  PostgreSQL 16, an 8 MB drawing's picture in 2.6 ms where it took 44).
- A picture anybody may see is shown at once from what the phone kept, and
  asked about again quietly behind it (`private, max-age=60,
  stale-while-revalidate=604800`). The site's own two pictures, both hands
  and an answer's tile, keep by the same words (posts.PICTURE_KEPT, held to
  Skribl's). What only some may see is still kept by nobody.
- What it costs, said plainly: a phone that already showed a picture can
  show it again, where a page still shows it, after its drawing has gone
  (private, taken down, deleted, or its maker blocked that person): for up
  to a minute, then once more, until the quiet ask replaces it. A page made
  after that does not show it.

Checks: `verify_previewcache` 1, 2, 7 and 9 (each part shown red with it
broken), on SQLite and PostgreSQL.

## 81. The map, part three: one drawing, two faces, and art posts (the owner's "all yes", Dec 7 and 8)

The owner, Dec 7, about 6:45 PM Mountain Time, "New ideas 12-7": "Artists
should be able to post just .skribl without posting words through make.
They make the .skribl and they push post as art. Which will get reposted
or quote posted. No replies, only reposts or quote posts if you want to
communicate with post. Bottom foot of gallery maybe diff color (or some way
to diff posts from art posts)". And: "Way to go straight to skribl from
Home Screen. Then skribl has to act same with access like blooby. Gallery
has to be same (maybe diff look if it makes sense, but must be same in
content). Also it seems like link on skribl links to post not independent
player? ... There seems a lot of conflicting ways or at least many ways to
reach the same art. The editor and blooby should be conjoined yet
separate, so a link should be either post, or standalone player. Let's
really integrate but be able to coexist."

**What was there.** Three doors to one drawing: its player (`/s/<id>`,
Skribl's own page, anybody's), the post that carries it
(`/p/<id>`), and its own page on the site (`/b/<id>`, a
drawing shown outside a post, the Pad's own share, with hearts and comments
of its own). Two Galleries holding different drawings: the site's, every
drawing of the site's people in a post or not; Skribl's own (`/gallery`),
public drawings by people not on the site too. One Home Screen app at
blooby.app (Blooby, opening on Home); Skribl's own icon only at the demo's
address. Two ways in: the site, which anybody reads and joins by
invitation; the Pad, which anybody draws on and, signed out, posts to
Skribl alone.

**The owner's decisions**: Dec 7, about 7:30 PM, "all yes, mock 4 first"
to Cal's seven; the mocks (below); Dec 8, about 7:10 AM, "c, the gold
pill", then "all yes, go" to the last four.

1. **One drawing, two faces.** A drawing has two links, each with one job:
   its player, the art alone, for anybody, anywhere (skribls.net too); and
   its post, the art in conversation on the site. The third door goes: a
   drawing shown outside a post becomes an art post, and its old link
   forwards there.
2. **Two kinds of post.** A post: words, and maybe a drawing; replies
   welcome. An art post: the drawing alone, posted as art from the Pad or
   Flip; hearts, reposts, quotes and draw-backs, and no word replies.
3. **Art posts are on Home too**, not only in the Gallery.
4. **Art is told by a gold Art pill** (the mocks' round five, c). Where a
   post's head says its person's name, an art post's says its title, in
   bold italics, with a small gold pill beside it, a palette and the word
   Art, and the artist under it ("Ana Ruiz · @ana · now"). The pill is 24px
   tall, butter gold with a one-pixel gold line (#fff0bf, #e9b93a; its
   words #6e4b00, 6.92:1), and in dark a deep gold with bright gold words
   and a deeper gold line (#3a2e0e, #ffd774, 9.65:1; the line #8a6a1c, as
   the approved shots drew it: section 82). Gold is art's own colour, never the
   draw-back's lilac. The palette is new to the icon set, drawn in its pen
   (24px, its 2.1 line, round ends). It shows wherever art sits beside
   posts: Home, a post's own page, a profile's Posts.
5. **The Gallery is art**, on a wall of its own (round three's art-only
   wall, its b): no tile behind the art; the drawing hangs on the page with
   one crisp edge, 30px between rows and 18px across; under it its title in
   bold italics, then "Ana Ruiz · 15 sec". Draw-backs and posts' drawings
   live on Home and in each profile's Posts, and the draw-back's lilac foot
   (Dec 6, L3) leaves the Gallery with them. This takes the Gallery back
   toward the owner's Nov 13 "the gallery which is just the skribls (not
   post)", from Nov 14's every skribl.
6. **Posting as art asks for a title**; left blank, it is Untitled.
7. **Draw-backs in Home stay as they are.**
8. **Skribl's own Home Screen icon at blooby.app**, opening the Pad, with
   the site's sign-in: signed out you can draw, and posting asks you to
   sign in. (On an iPhone each Home Screen app keeps its own sign-in, so
   each asks for the passkey once.)
9. **Skribl's Gallery holds the same drawings as the site's** at
   blooby.app; its look may be its own.
10. **Skribl alone stays as it is**: its own Gallery, its own player,
    posting without accounts (section 1's three layers; FUTURE 6ah, "one
    Skribl, two doors").

**What it replaces**, said so nobody restores it by accident: section 16's
Gallery of every skribl (Nov 14), its "drawing shown outside a post ... the
same tile, opening its own page"; section 17's "a drawing shown outside a
post (the Pad's own share, `/b/<id>`) keeps its own hearts and
comments" (its conversation moves to its art post: one drawing, one
conversation, still); and the Gallery's lilac foot for a draw-back.

**The mocks**, https://claude.ai/artifact/MvGczc5D526g1fbMUkdBEq (its
history keeps every round), on the real site with test people and the
owner's own drawings, a 402px touch phone and a desk, light and dark, each
round with today beside it and its contrast measured:
- round one (an art post's foot in a colour of its own, a mat, a post's
  words): "I don't like any of those choices";
- round two (the foot in gold or mint, a gilded edge, the art's title, the
  Gallery as art): "3 is the best idea but it's not right yet";
- round three (the title three ways, in a mixed Gallery and on art's own
  wall): "I like the look of art only on the gallery wall, but the
  difference between posts and art only in the home feed still doesn't look
  right";
- round four, Home (art hung full width, on its tile, under a picture
  lamp): "no. maybe show me a tag or icon that distinguishes it as art
  along with the title and artist so it kind of stands out";
- round five (an Art pill with a palette or a frame, lilac or gold, the
  palette alone): "c, the gold pill".

**The order**, one PR at a time, each screen checked against its mock
before it merges:

1. This map (docs).
2. Art posts: Post as art from the Pad and Flip on the site (the title,
   Untitled when blank), the art post's head with the gold pill, no word
   replies; the drawings shown outside a post become art posts, their
   hearts and comments with them, `/b/<id>` forwarding to the art
   post: two links per drawing.
3. The Gallery wall, art only.
4. Skribl's own Home Screen icon at blooby.app with the site's sign-in,
   and Skribl's Gallery the same drawings.

**Pad and Flip.** Shared: Post as art is the Post sheet's, both editors',
on the site only; Skribl alone posts as it does today.

## 82. Art posts, step 2a: the art post itself (Dec 8)

Section 81's decisions 2, 3, 4 and 6, built: an art post exists, shows as
round five drew it, and takes no words. Nothing in the Pad or Flip posts one
yet (step 2b, Post as art, waits on the owner's pick from round six of the
mocks, https://claude.ai/artifact/MvGczc5D526g1fbMUkdBEq); the drawings
shown outside a post become art posts in step 2c.

**The data.** `social_posts.is_art` (migration ff00b5fb4ed9), kept for good
as `is_quote` and `is_drawback` are, and `ck_social_posts_art_alone`: an art
post is a drawing and nothing else, no words of its own, no quote, no
draw-back. Going down refuses while any art post is there.

**Posting.** `POST /posts` takes `{"art": true, "title", "payload"}`:
a new drawing alone. The title is one line, its spaces tidied, at most 80
characters, nothing hidden or turned around (`posts.check_title`); blank, or
not sent, it is "Untitled" (the owner's "Untitled if blank"). It is kept as
the drawing's own title in Skribl, so the player (`/s/<id>`) says the same
name: one drawing, one name, on both its faces. The drawing is unlisted in
Skribl, as every post's is. Refused, nothing made: with words, beside a
quote, as a draw-back or with an older drawing (`art_alone`), a title past
80 (`title_long`) or with a hidden character (`title_chars`), "art"
anything but true (`bad`), no drawing (`empty`).

**The head** (round five's c, the gold pill), on Home, a profile's Posts
and the art's own page: its title where a post's name is, 17px, 700, in
italics, cut with … where it runs on; the Art pill beside it, 24px tall,
art's palette (new to the icon set, in its 2.1 line) at 16px and the word
Art at 13px 600; under it the artist, @handle and when ("Ana Ruiz · @ana ·
now"; on its own page "Ana Ruiz · @ana"). The pill's gold is three tokens,
`--art-fill`, `--art-ink`, `--art-line`: #fff0bf, #6e4b00 (6.92:1),
#e9b93a; in dark #3a2e0e, #ffd774 (9.65:1), #8a6a1c. The dark line is the
deeper gold the approved shots drew (read off their pixels); section 81 had
said "bright gold ... line". Built on the very scene round five shot, the
cards match its pictures pixel for pixel on a phone in light and dark and a
desk in light; on a desk in dark only a time label differs ("1m" for
"now": that shot was taken a minute later).

**The taps**, as on every card (social.css, EASY TO OPEN): the face and the
artist's name open their page, the time the post, each 44px to a finger;
the title is no link of its own, the card's own ground, which opens the
post. Its row has no cloud: its repost, its heart, its pen and the ⋯.

**No word replies** (`comments.On.quiet`): a comment, a drawn answer and a
reply on an art post are refused (403, `art_quiet`: "This is art now: it
takes hearts, reposts and draw-backs, not replies."), its maker's too, and
nothing is made in Skribl; its page, a comment's page on it and a page of
its comments (Load more) offer no box, no "Say something" and no Reply,
signed in or out. A comment from before it was art (a drawing shown outside
a post, step 2c) still reads. Its hearts, reposts, quotes and draw-backs are
any post's: `On.open_to`, which they ask, is untouched.

**Its own page**: the same head; Draw back stays in the bar at its foot;
its tab says "The cat, in one go by Ana Ruiz on Blooby", and its drawing's
full screen names it by its title, the artist under it. The page's top
still says "Post": an art post is a post.

`harness/verify_socialart.py` holds all of it (27 rows); each row was
shown red by breaking its part, and green as built (DECISIONS.md, "Art
posts, step 2a").

**Pad and Flip.** Not touched in 2a; Post as art is 2b, in the shared Post
sheet or the composer, as the owner picks.

## 83. Art posts, step 2c: the third door goes (Dec 8)

Section 81's first decision, for the drawings already there: "a drawing
shown outside a post becomes an art post, and its old link forwards there."

**Which.** Every drawing shown outside a post that everybody can see: the
Gallery's own (`gallery._reads`), a skribl one of the site's people shared,
public in Skribl, in no post, never a face or a comment's drawing.

**Kept to its link, left as it is** (Cal's reading, until the owner says
otherwise). One its maker kept to a link, the Pad's own share without its
gallery tick or one hidden with the eye, is its maker's alone on the site
(its page answers nobody else). Making it an art post would put it on Home
and in their Posts, where they never put it, so nothing here touches it.
One its maker's eye later shows in the Gallery waits like any other, and
the next start makes it art.

**How** (`social/art.py`): as its maker would post it with the composer's
Yours, with no words and marked art, in one transaction. The post's row
names the skribl, AT THE MOMENT THE DRAWING WAS MADE, so Home holds it where
it always stood and nothing jumps to anybody's top. Then its hearts,
comments, bookmarks and quotes move onto it (the same four moves Yours
makes). Its maker's own defaults for who may draw back and quote, as on a
new post of theirs. Nothing changes in Skribl: its title is the art's.

**After.** Its old page, `/b/<id>`, goes on to its post, as it
always did for a post's drawing. Its card has the gold pill and its title,
on Home and in its maker's Posts. A comment from before still reads, and
nothing takes an answer (section 82).

**When.** `flask social art --write`, a batch at a time, each committed;
`gunicorn.conf.py` runs it once each start, after the site's chain and the
people's words; without `--write` it only counts. A drawing shared outside
a post between two starts shows as before until the next one (each merge
redeploys the site, so that is seldom long; step 4 closes that door:
Skribl's own Home Screen app at blooby.app will post art through the
site).

`harness/verify_socialart.py` section 5 holds it (DECISIONS.md, "Art posts,
step 2c").

**Found by Search** (a bug from 2c, fixed the same morning). An art post
has no words, and Search reads a post's words; its title is its drawing's,
in Skribl, which the site's Search cannot read for a drawing that is a
post's (unlisted). So a drawing shown outside a post, findable by its title
until 2c made it art, was found by its maker's name alone. The post keeps a
copy of the art's title (`social_posts.title`, migration 0b41d6f7908b),
set with Skribl's when it is posted (2a) or adopted (2c), and given to any
art post from before by `flask social art --write`'s second pass, from
Skribl through its seams; Search reads it beside a post's words. The head
still says the title as Skribl keeps it: the two are set together.


## 84. Art posts, step 2b: Post as art, in the editors' own Post sheet (Dec 8)

Section 81's second decision, where you press it: round six's A, the
owner's "all yes" (Dec 8, about 12:25 PM) to all three of its questions.
Built on round six's very scene, the sheet matches its pictures pixel for
pixel, a phone and a desk, light and dark.

**Where.** Make, then Draw or Flip: the editor's own Post sheet, the one
its Add opens. A pill takes the sheet's head: **Post as art** | **Add to a
post**, Wrap's own pill, 44px, its edges on the fields' edges. Under it,
while art is chosen, "It goes on Home and in the Gallery, on its own". Art
asks the title first, at the top of the sheet's fields ("Untitled" when it
is left blank, as section 81 says), and the sheet's button says Post as art
with art's palette. Add to a post is the sheet as it was.

**Where it starts.** On Post as art when nothing is written in Make, and on
Add to a post when something is; switched, it keeps the person's choice
until Make offers it again. **Switching glides** (the owner, Dec 8: the
pill "has problems gliding"; `lib/postsheet.js` settle()): art's title
grows or folds away over the sheet's own glide (0.38s), its gap with it,
so the sheet and the pill on it move frame by frame (70px on a phone, 35
on a desk, where the card stays centred); turned back halfway, it turns
from where it is; under Reduce Motion, at once. Make offers it wherever its editors open for a
post of one's own: its Draw and Flip, Edit drawing, a draft's tile on a
profile, How it works' editors. Never drawing back or quoting, and never on
a face, a paper or a tune (their editors carry no pill at all).

**Posting.** The editor still publishes nothing (Skribl's compose mode): the
drawing goes back to Make marked as art with its title, and Make posts it
(`POST /posts`, `{"art": true, "title", "payload", "key"}`, section 82)
while the sheet says Posting…. Posted, the art's own page opens, its title
and gold pill on it (the first steps' own page where they have one). What
was written in Make stays there for a post of its own; a drawing that was
the post's went with the art. Refused, the sheet says why in Make's words
and its button says Try again, which posts it once (its key kept).

**Skribl stays its own.** The words are the site's, sent with the offer
(`composehost art`, `skribl:compose:art`; docs/INTEGRATION.md); the palette
is Skribl's own copy of the site's. A host that offers nothing sees the
sheet as it was.

**Pad and Flip:** shared. The sheet is both editors' (`lib/postsheet.js`,
`_skribl_post.html`), and each hands the art back through the same
`editor_compose.js`; Flip's hand-back waits for Make's answer as the Pad's
does.

`harness/verify_socialart.py` section 7 holds it (DECISIONS.md, "Art posts,
step 2b").

## 85. Art posts, step 3: the Gallery is art, on a wall of its own (Dec 8)

Section 81's fifth decision, built as round three of the mocks drew it (its
art-only wall, its b), pixel for pixel on the very scene it shot, a phone
and a desk, light and dark.

**What is in it.** Every Gallery (everyone's, with Following, Everyone, Hot
and Moving; a person's Gallery tab; the first visit's six) holds art: the
site's people's art posts, and a drawing shown outside a post that waits to
be made art (step 2c, at the next start). Never a post with words, a quote
or a draw-back: they live on Home and in each profile's Posts, and the
draw-back's lilac foot leaves the Gallery with them. Moving is the art drawn
back on most. The Gallery's own search box finds art (its title, its
maker's name and @handle). SEARCH'S OWN PAGE is no Gallery, and still holds
every drawing (Cal's reading, until the owner says otherwise: the decision
was the Gallery's).

**Art's tile.** Its title in italics, 15px 600, then its artist and how long
it took, "Ana Ruiz · 15 sec" (a Flip, its pages), 13px in the second ink,
each one line, cut with … where it runs on. At the end of the artist's line
the pen and its count (round seven's a, the owner's "all yes", Dec 8: Nov
29's pen and its count by the name, on art's own line), nothing at none,
the name and time giving way to it; its link names the title, the artist,
the time and the draw-backs. No hearts or plays on the wall: they stay on
Search's tiles of posts and on the cards.

**The wall** (`.gal-grid.is-wall`, on the Gallery's grid, a person's tab and
the first visit's): no tile behind the art (the Gallery's tiles of Nov 21
give way to it); the drawing hangs on the page with one crisp edge, one
screen pixel of the cards' line round its picture of 6px corners, 30px
between rows and 18px across. Search keeps its tiles, art's tile among
posts' with its title, as round three's mixed Gallery drew it.

**A person's Gallery with no art** says so: "No art here yet. When you post
a drawing as art, it shows up here." (on another's, "No art from Ned yet.
When Ned posts some, it shows up here.").

**Held until 2b.** An art-only Gallery with no way to post art from the
editors would be all but empty, so this merges after Post as art.

`harness/verify_socialart.py` section 8 holds it (DECISIONS.md, "Art posts,
step 3").


## 86. Art posts, step 4: Skribl's own app at blooby.app (Dec 8)

Section 81's decisions 8 and 9, as round nine of the mocks drew them, and
the owner's "I'll say yes to all" to its six picks (Dec 8, about 6:40 PM):
a row in the ☰, Skribl on your Home Screen, opening the Pad with Skribl's
own steps; the Pad opened from Skribl's icon saying "skribl pad" (inside
the site it stays "blooby."); signed out, its Post asks you to sign in with
your passkey and keeps your drawing; signed in, its Post is Make's Post
sheet (Post as art | Add to a post); Skribl's Gallery holding the site's
art, in Skribl's own look; both icons as they are. Built one piece at a
time; each piece is said here as it lands.

**Skribl's Gallery holds the site's.** At an address the site is at the
top of (`SKRIBL_SOCIAL_HOME_HOSTS`, blooby.app), Skribl's own Gallery
(`/gallery`), its search and its listing hold what the site's Gallery holds
(`social.gallery.gallery_skribls`, the Gallery's own read for nobody in
particular): its art, and the drawings shown outside a post that wait for
the next start to be made art. Never a post with words, art its maker hid
from the Gallery, anybody taken down, or a drawing nobody on the site made;
the viewer's blocks and mutes narrow it, as on every listing. Its cards are
Skribl's own: a tap plays the drawing. At every other address, the demo's
own name among them, Skribl's Gallery is as it was, the public drawings
(decision 10). Through the seam Skribl gives any host for this
(`skribl.set_gallery_source`, docs/INTEGRATION.md "What your Gallery
holds"), which can widen Skribl's listing only to what anybody with a
drawing's link can already open, never to a private drawing or a letter.
`harness/verify_socialart.py` section 9 and `harness/verify_hostseams.py`
hold it (DECISIONS.md, "Art posts, step 4, piece one").

**Posting from Skribl's own app.** At the same addresses, the Pad and Flip
on their own pages (the app Skribl's own Home Screen icon opens) post on
the site (`social.compose.skribl_post_target`, through the seam Skribl gives
any host for it: `skribl.set_post_target`, docs/INTEGRATION.md "Posting
from Skribl's own pages"). Signed out, their Post asks you to sign in, over
your drawing's picture: "Post it on Blooby", "Sign in first. Your drawing
stays right here while you do.", Sign in with a passkey (Face ID, Touch ID
or Windows Hello, no password), that Blooby is invite-only for now, and
Keep drawing. The drawing is kept by the editor's own autosave, and signing
in comes back to the editor with its sheet open again. Signed in, their
Post is Make's Post sheet: Post as art, chosen, with its line and its title,
posts the drawing as art through Make's own address and opens its page (a
refusal said in Make's words, Try again sending the same key); Add to a
post ("It goes into Make, where you add your words") hands the drawing to
Make in this browser and opens Make with it, for the words. Either way the
drawing stays in the editor as after the editor's own Post: a step back
finds the Pad as it was left, and nothing is lost if the post is never
written. Never in Make, where the
editors hand their drawing back as always; at every other address, the
demo's own name among them, the Post is Skribl's own (decision 10).
`harness/verify_socialart.py` section 10 and `harness/verify_hostseams.py`
hold it (DECISIONS.md, "Art posts, step 4, piece two").

**"skribl pad" in Skribl's own app.** Added to the Home Screen from the
Pad, Skribl is its own app: its own name and icon, opening the Pad. At the
site's address, the Pad and Flip in that app now wear Skribl's own mark and
name ("Skribl Pad", "Skribl Flip") and say Skribl's hello; everywhere inside
Blooby (in Safari, in Blooby's own app, and Make even inside Skribl's app)
they still say "blooby." Skribl's install opens the Pad with `?app=1`, and
the first page of that app's visit keeps it in a cookie of Skribl's own;
on a phone a Home Screen app keeps its cookies to itself, so it is that app
alone (skribl/brand.py `in_own_app`, docs/INTEGRATION.md "Your brand on
Skribl's editors"). A Skribl icon added before this opens the Pad without
saying so, and wears "blooby." there until it is added again.
`harness/verify_hello.py` (the site's part), `harness/verify_hostseams.py`
and `harness/verify_identity.py` hold it (DECISIONS.md, "Art posts, step 4,
piece three").

**Skribl on your Home Screen, from the ☰.** On an iPhone or an iPad in a
browser tab, where the ☰ already has Add to Home Screen (Blooby's own), the
row under it is "Skribl on your Home Screen", with Skribl's own icon in
small (22px, an icon's 6px corners). It goes to the Pad with Skribl's own
steps already up ("Add Skribl to your Home Screen": ⋯ then Share, Add to
Home Screen, Open as Web App on and Add), after the Pad's first-open hello
if that comes; the address forgets the ask, and the Pad's one-time card
about the Home Screen is put away, as the steps were asked for. In
Blooby's own Home Screen app on an iPhone or an iPad (since Dec 9, the
cohesion review's sixth decision, A), where nothing can be added from
inside, the row sits under Settings and opens a card instead, on the site's
own steps' paper: Skribl's icon, "The Pad and Flip, full screen, beside
Blooby", three steps (Tap Copy link; open Safari, paste it and go;
Skribl's own steps open there), "Blooby's app can't add an icon itself;
Safari does. Skribl keeps its own sign-in, as Blooby's app does.", Copy
link (the row's address, whole: "Link copied.", or the link to copy by
hand) and Got it (`_homescreen.html` skriblSteps, `social.js`
skriblCard; section 19 of verify_socialapp). Not on Android (its browser
offers its own install on the Pad) and not on a desk, where there is no
☰. The Pad there wears "blooby." (it is inside Blooby,
in Safari); the app added from it is Skribl's, and says "skribl pad"
(piece three). Through Skribl's own way in for any host (`?homescreen=1`,
docs/INTEGRATION.md "Your brand on Skribl's editors"). `harness/
verify_socialapp.py` section 4 and `harness/verify_identity.py` hold it
(DECISIONS.md, "Art posts, step 4, piece four"). With it, step 4 is whole.

## 87. A name on every icon, and a card for each (Dec 8)

The owner, Dec 8: "can you check every icon to make sure there are
tooltips, or help menus to show you how to use it (if it's a tool). I feel
like blooby is lacking a lot of that." The census (round eight of the
mocks): every icon on the site had a name for a screen reader, but on a desk
16 of the 24 it shows said nothing to a mouse (every post's Like, Repost,
Comment, Draw back and More among them), and a phone's 10 more could not
hover at all. Round eight's B, the owner's "I'll say yes to all" (Dec 8,
about 6:40 PM): the editors' own help on Blooby, so Blooby and the Pad teach
the same way, a name on hover and a card when you ask, with the table's
words and one Help cards switch. Two pieces, said here as they land.

**A name on every icon, on a desk.** Rest on an icon and its name comes up
over it after the editors' pause (0.38s), as on the Pad and Flip: Skribl's
own tip (lib/tooltip.js, tooltip.css, on every page of the site), in
Blooby's lilac, its second button's ground (its words 14.11:1 on it light,
11.5:1 dark, the mock's), 12px, centred on the icon and 8px above it (below
where there is no room). A key's focus shows it at once. The words are the
table's: Home (the mark), Comment and Reply (the clouds), Repost, Like, Draw
back, More (every ⋯), Follow, In the Gallery (the eye); a title the site
had before (a drawing's Full screen and Repeat, a person's Share and More,
Flows' arrows) says its own words in the same tip now. The drawing itself
has none (a tap pauses it). Never on a phone, where there is no hover and a
tip on a tap would cover what was pressed. It floats, so it wears the
editors' one short shadow, and only while it is up: at rest the site still
has none. `harness/verify_socialapp.py` section 17 holds it (DECISIONS.md,
"Tips and cards on Blooby, piece one").

**A card for each.** Hold an icon on a phone half a second, or rest on it
two seconds on a desk, and its card opens over it: the Pad's own card on
the button (lib/learncard.js, learncard.css), in Blooby's white and lilac,
with the icon's name and the table's one kind sentence (social/cards.py),
More (How it works) and Got it (on a desk, "Move away to close", as the
Pad's own card says there). Draw back's card plays How it works' own
draw-back, their cat and then the yarn ball drawn back on it. The card is
300px, its arrow on the icon, which is ringed while it is up (12px corners,
as the mock had it); its name 17.95:1 light and 14.05:1 dark, its sentence
7.56 and 8.59, More 8.26 and 8.39, Got it white on the purple 5.33. A quick
tap is still a tap, and the lift after a card opens presses nothing. Every
icon in the table has one, the phone's bar and top included. One switch:
the editors' Help cards row in Settings turns Blooby's cards off too.
`harness/verify_socialapp.py` section 18 holds it (DECISIONS.md, "Tips and
cards on Blooby, piece two").

## 88. Edit post (Dec 9)

The owner, Dec 9: "can we create a way to edit a post? so I can edit .skribls
that are posted? or a library type thing where all the .skribls that I've
posted reside so I could go back and edit them or post them again if I
wanted?" Two answers of theirs had waited for it: Nov 14, yes to editing a
post's words, shown "edited" (section 17's smaller things); Nov 25, "an edit
makes a new version, and a draw-back keeps the version it answered" (Draw
back, two hands, its second answer). Mocked (the real site's screens with the
change laid in, light and dark, a touch phone and a desk), then "all yes,
build it". Your page is the library already: Posts holds every post, Gallery
your art, each opening its post, where Edit post is. DECISIONS.md, "Edit
post, built", has the five answers, and "Edit post, part two" the last
three: Undo reaching the posted lines, Post again, and Skribl's Library's
Edit.

    /p/<id>/edit            GET: what an edit opens with (yours alone): the
                            words as typed, an art post's title, its
                            drawing's id and the editor that made it,
                            whether it answers somebody, how many
                            draw-backs answer it. POST: {"words"}, {"title"}
                            (art), {"payload"} (its drawing, never a
                            draw-back's), any of them; a whole drawing's
                            size, as a post

THE ⋯: on your own post, not taken down, the first line is Edit post
("Change the drawing, words or wrap. Hearts and comments stay."), where Wrap
it again was. Wrap it again moved inside the edit: beside Edit drawing in
Make, and on the Save sheet in the Pad. The menu is as tall as it was.

WHERE IT WAS MADE: a post with words opens Make as "Edit post" (Cancel, the
title, Save), its words, its drawing with Edit drawing (the editor that made
it, every line there) and Wrap it again (that editor with its own Post sheet
open on the drawing), no Remove (a post keeps its drawing), no Draw, Flip or
Yours, and no who-can-draw-back line (that is the ⋯'s). A draw-back's drawing
shows as it was drawn; its words change. Art opens the Pad or Flip over the
page, its button Save with a check, its sheet "Save your changes" and what
stays ("It stays where it is, with its hearts and comments.", and "A
draw-back keeps the drawing it answered." where one does), the title as it
was posted, the wrap and the speed, and Save changes. Put away unsaved,
nothing changes, and what Make held for a post of your own is back.

SAVED: the post keeps its place on Home and everywhere (its time is its
posting's), its link, hearts, comments, reposts and bookmarks, and says
"edited" by its time on its page and its card (since Dec 10, the word alone
on the site's note lilac, the dot before it the line's own: the owner's "A
lilac, build it"; DECISIONS.md, "'Edited', a little note"). Nobody is told; somebody its
new words newly name is told as a mention is. A changed drawing is Skribl's
newest version (docs/INTEGRATION.md, "Changing a posted drawing"): its date
and plays with it, its old link sending people on, the version a draw-back
answered kept beside it and played under the answer, every version gone with
the post.

UNDO REACHES THE POSTED LINES: in the Pad, a drawing opened to edit keeps its
history (the editor's own thirty lines), so Undo takes a stray line out of
the drawing and out of its replay, and Redo puts it back; Flip's pages the
same, a page at a time.

POST AGAIN (the repost sheet's third line, on your own drawing, never on a
draw-back, which holds somebody else's lines too): "A copy in a new post.
Change it first if you like." Make opens with the copy attached (Edit
drawing, Remove); posted, it is a new post with a new drawing and its own
hearts and comments, and the first stays as it was.

    /p/<id>/again           GET: your post's drawing whole, for the copy (its
                            photo and music as data), the editor that made
                            it, and its two pictures' addresses

## 89. Signed out, Make is Make (Dec 9)

The cohesion review walked Blooby and Skribl as nine kinds of people
(DECISIONS.md, "Blooby and Skribl, walked"); its third and fourth decisions,
mocked and answered "All yes" (Dec 9, "Blooby and Skribl, decisions 2 to 5,
mocked"), are built: somebody signed out meets the Make a member does, not a
sheet with two doors, and the words say drawing. DECISIONS.md, "Signed out,
Make is Make, built".

MAKE: Home's "Make a drawing", the bar's Make and the rail's open the
composer without a face or Yours (nothing of yours yet): the words, Draw and
Flip, Skribl's editor rising over it as for anybody. Post asks instead of
posting, on the site's own sheet: "Post this?" for words alone, "Post your
drawing?" with a drawing, then "Sign in to post it. It stays right here
while you do.", Not now and Sign in. Not now leaves Make as it was; Sign in
comes back to `/?make=kept`.

KEPT ACROSS SIGNING IN: what Make holds signed out is kept on the device as
a member's is (the composer's kept store, IndexedDB `blooby-compose`), under
a key of its own, `~out`. Sign in's way back opens Make on it, kept under
the member's own key from then on, and the signed-out copy goes. A member's
own words kept from before are never put over: they come back, and what was
kept signed out waits.

POST AS ART, signed out, in the Pad's or Flip's own Post sheet: the drawing
is handed back to Make, Skribl's compose protocol telling the editor it was
kept (`skribl:compose:kept`, `pad.kept()`: docs/INTEGRATION.md), so the
editor puts its sheet away as it was, never left saying "Posting…"; the
editor goes down, and the ask comes up over Make holding the drawing.

THE WORDS: "drawing", not "skribl", where a person reads them: Make a
drawing (Home, Activity's empty page), the face picker's five lines, and the
rules' line about the Gallery. Skribl's own pages keep their words, and
"Skribl on your Home Screen" its name.

A SITE WITHOUT ACCOUNTS (no session handed to `init_social`) keeps Make's
two doors into Skribl's Pad and Flip: there is nobody to post as. Found on
the way: from #1260 (Dec 8) every page of such a site answered 500, base.html
asking for How it works' address, which only a site with accounts has; it
asks only with accounts now, and verify_social 3 serves such a site and asks
its two doors there.

Checks: `verify_composer.py` 1 and 13, `verify_social.py` 1, 3, 6 and 7.

## 90. Skribl's pages use Blooby's places at its address (Dec 9)

The cohesion review's second decision, mocked and answered "All yes" (Dec 9,
"Blooby and Skribl, decisions 2 to 5, mocked"): at the site's own address
(`SKRIBL_SOCIAL_HOME_HOSTS`, blooby.app), Skribl's own pages stop being a
separate place. DECISIONS.md, "Skribl's pages use Blooby's places, built".

THE WAY BACK: the Pad's and Flip's own pages, come to from a page of the
site, lead with a ‹ in the place and at the size of the ✕ they lead with in
Make (the Pad's 40px button on a phone, 44 on a desk, the name beside it at
the same 58px), so the Pad wears one header in Make or not. It goes back
where you came from, the browser's own Back, and the drawing is kept as on
any leaving. Opened fresh, or from Skribl's own Home Screen icon, there is
nothing to go back to, and no ‹: the header is as it was.

THE ☰'S ROWS say where they go: the Library tile is "Your page" (a person for
its icon), your page on Blooby; Public gallery is "Gallery", "Everyone's art on
Blooby", the site's Gallery. Flip's ☰ is the same menu.

SKRIBL'S GALLERY AND LIBRARY THERE send people on: `/gallery` to the site's
Gallery, `/library` to your page (`/you/page`: your profile, or Sign
in first and then back to it).

    /you/page               GET: your page, whoever you are: your profile, or
                            Sign in first and then your profile

SKRIBL'S OWN APP AND THE DEMO'S OWN NAME keep Skribl's: no ‹, Library and
Public gallery, Skribl's own pages. Through the seam Skribl gives any host for
this (`brand_resolver`'s `back`, `library` and `gallery`, docs/INTEGRATION.md
"Your brand on Skribl's editors").

Checks: `verify_socialart.py` 11 (and 9, Skribl's own Gallery page in
Skribl's own app), `verify_hostseams.py` (the seam).

## 91. A drawing's link at Blooby's address shows the way to Blooby (Dec 9)

The cohesion review's fifth decision, mocked and answered "All yes" (Dec 9),
with the fourth's last words: a Skribl link (`/s/<id>`) at the site's own
address stays the art alone (the owner's choice of Dec 7), and now shows the
way to Blooby. DECISIONS.md, "A drawing's link shows the way to Blooby,
built".

"‹ BLOOBY": Skribl's own way home, the pill built for a host and never on
here until now (36px tall, 12px from the corner, its 44px tap; the page under
it 18px lower on a phone), going to the drawing's place on Blooby (the
owner's "All yes" to the link mock, Dec 9): its post, for whoever may see
it; its own page, where it is shown outside a post; Home, for a drawing
nobody on Blooby made (`social.posts.drawing_home`, asked by `app.py`
`_site_brand` for Skribl's player page).

"✶ MAKE YOUR OWN" (not "Make your own Skribl", the fourth decision's words)
opens Make on Home, signed in or out (`/?make=open`, compose.js: the
address forgets the ask). The same button where a drawing is not there says
the same. A drawing this browser made still says "Back to Pad".

THE ⋯'S GALLERY is the site's, "Gallery", as the ☰'s is (section 90).

Skribl's own app at the site's address, and the demo's own name, keep the
link page as it was. Through the seam Skribl gives any host for this
(`brand_resolver`'s `home` and `make`, docs/INTEGRATION.md).

Checks: `verify_socialart.py` 12, `verify_hostseams.py` (the seam),
`verify_linkpage.py` (the pill for any host).

## 92. A post's link, shared (Dec 9)

The owner's "All yes" (Dec 9) to the link mock (DECISIONS.md, "A drawing's
link shows the way to Blooby, built": the owner's "Can we make a link that
links to the player as well as post?", "it is critical"). Two links, each
saying what it gives, and a preview card for the post's.

A POST'S PREVIEW CARD: Blooby's pages carried none, so a post's link pasted
in a message showed its title and, at most, Blooby's icon. A post's page now
says, for whatever draws the preview: its title (art) or its words (cut at
90 characters), "by <name> on Blooby", the post's own address, and the
drawing's picture as Skribl's own card for it (`/s/<id>/card.png`, the one a
drawing's link has); a post of words alone, Blooby's own picture. Nothing on
the page itself changes.

COPY DRAWING LINK, in a post's ⋯ right under Copy link, on a post with a
drawing: "Copy drawing link", "Just the drawing, playing full screen." It
copies the drawing's own link at the address you are on (`/s/<id>`: the art
alone, Skribl's player), whose "‹ Blooby" leads back to the post (section
91). Copy link and Share… still give the post.

Checks: `verify_socialart.py` 13, `verify_icons.py` (the row's icon, a
sheet's one height).

## 93. The strip under a shared drawing says "blooby." (Dec 10)

The owner, Dec 10, of the strip under the drawing on that card (the mock,
claude.ai artifact 8TVhEDEjQU3sS8yxo4wMTT): 'Just "blooby." No blooby icon'.
The card is painted by the editor that posts the drawing (Skribl's
`lib/postedcard.js`, one module for the Pad and Flip); where the page wears a
host's mark at its top, as the Pad and Flip wear the site's at its own address
(`brand_resolver`'s `mark`, docs/INTEGRATION.md), the card wears that mark
under the drawing in place of Skribl's star and name: the site's word drawn in
Skribl's hand, in the purple that reads on the card's dark ground (#8f74ff,
5.3:1), its period in Blooby's blush (6.9:1), centred, the y's tail clear of
the edge. A drawing posted from Make, from the Pad or from Flip at the site's
address shows it when shared; Skribl's own app, and the demo's own name, keep
Skribl's. Drawings posted before keep the card they were posted with: it is
painted once, at posting.

Checks: `verify_socialart.py` 14 (read off the card's paint).

## 94. Comments: rows, drawn apart (Dec 10)

The owner, Dec 10: "I also want to fix the comment section. I'm not really
happy with the way it looks now ... it just seems kinda goofy. lets make it
more high end, but still with a tiny artsy sloppy skribl style." Of the three
looks mocked on the real post page (claude.ai artifact XxpwxYjaKvnLhkVc8uFeFK:
A rows, B paper tiles, C quiet bubbles), "I like A", with two changes to its
thread line: the same room above the next face as under the first, and "not
perfectly straight, but don't put the squiggle".

- **No balloon.** Nothing is drawn round a comment's words: the drawn
  balloons (section 51, Nov 27), the hand-drawn line (section 55, Nov 28)
  and the Pen Loop (Dec 3) are gone, with `--balloon-ink` and
  `--balloon-line`; `comments.js` draws nothing. A comment is its face, then
  12px, its name (15px, 600), its time (14px), its words, its drawing and its
  row.
- **The pen line between conversations**: the feed's hand-drawn line over
  every conversation but the first, in the sheets' violet at 55% (1.51:1 on
  the light page, 1.91:1 on the dark), 22px from the row above to the next
  face. None over a reply.
- **The thread's line**: 4px under a face, 4px above the next face (or a
  muted reply's eye, a place's ring, the ⊕ of Read more); its run down from
  a face drawn by hand (a slow waver under a pixel either way), the short
  piece into the next face straight, so the two meet as one line and never
  squiggle; the sheets' violet at 70%.
- **A drawing in a comment is the whole row**, the words' column, before it
  plays and after (322px on a phone, 292 on a desk).
- A landed comment's glow and a hidden comment's quiet line start 12px above
  the face, under the pen line; High Contrast draws the lines in its ink.

Not changed: the comment you opened on its own page (its band), the way to
it, the box, the answer bar, Pad and Flip.

Checks: `verify_socialcomments.py` 51 (and 15, 38, 39, 45, 47 turned to the
rows), `verify_socialposts.py` 23, `verify_socialactivity.py` (a landed
comment's words on the tint), `verify_socialmentions.py`.

## 95. Comments: every other conversation on a band, a calmer line (Dec 10)

The owner, Dec 10, the same evening, with section 94's rows on their phone:
"The vertical line looks too wiggly. Remove the horizontal purple line
separating the replies. Then maybe each diff comment should have super subtle
background color that alternates? Mock some new looks." Of the mock
(claude.ai artifact V4Rj77B3mektQYQZB3VL2o: D every other conversation on a
band, E every other comment, F every conversation; the line now, a third, or
straight): "D and a third looks good".

- **No pen line** between conversations.
- **Every other conversation on a band**: the first, then every other one, a
  comment with the replies under it, in the Gallery tiles' colour
  (`--row-band`: white in light, obsidian in dark; 1.08:1 and 1.06:1 from the
  page), 16px round, reaching 10px past the faces and the words each side,
  4px between two conversations.
- **Each keeps its band**: the page bands its first page (`_comments.html`),
  and `comments.js` (`band()`) gives a comment that arrives the band the one
  beside it does not wear, at the top or a page loaded below, so posting never
  flips the list under it.
- **The thread's line at a third of its waver**: about a third of a pixel
  either way, the piece into the next face straight; still 4px from each face.
- A conversation you land on glows on its band's own shape; a hidden one's
  quiet line keeps inside the band.

Checks: `verify_socialcomments.py` 51 (the bands, as painted, nothing changing
colour as a comment arrives, the line's sway as painted, 0.15 to 0.5px) and 38
(20px before a new conversation); `verify_socialmentions.py` (a mention in the
first conversation reads on its band).

## 96. Comments: the light under every conversation, the groove drawn by hand (Dec 11)

The owner, of section 95's bands in dark on their phone: "Maybe lighter and
fade from top to bottom with a little groove line"; then, after mocks that
went lighter ("I guess I meant darker", "I want it almost imperceptible"),
"show me same as top illumination fade, but from bottom up"; then, of
Bluesky's line on every post: "I like the groove with light but like Bluesky
(isn't it on everyone?). Also, if we do everyone the light probably should
be fainter, and can line be hand drawn with groove?"; "I like E1"; and, of
light mode being more visible, "Yes, build matched". The mocks are listed in
DECISIONS.md's entry of the same name.

- **No band.** Every conversation is lit from below by the light the page
  wears at its top (`body`: Skribl purple, an oval; Pad's and Flip's), turned
  over and fainter: `--cm-glow`, 3% in dark and 2% in light since the
  owner's F3 (section 108; 6% and 4% until then, reaching past halfway), so
  the two read the same (about 1.02:1 from the page at the middle of a
  floor), as wide as the conversation and half its height, gone a quarter
  of the way up.
- **A groove drawn by hand** under every conversation but the last, edge to
  edge: a fine line with its glint just under it, waving under a pixel,
  Home's way with its line between posts; two wavers (`--cm-groove-a`, `-b`)
  taken in turn by section 95's every-other marking, so neighbours never
  match and nothing shifts as comments come.
- **Square** ("No boarder radius either"), and the landing glow with it.
- Windows' High Contrast puts the light away and draws the groove as a 1px
  line in its own ink.
- **The line under a post's date** (Dec 3's faint pen line, over what
  answers a post on its own page: its draw-backs, else its comments) is
  drawn as the groove too, since the owner's A the same day ("What should we
  do with the line highlighted in red?", then "All yes"): the same art
  (`--cm-groove-a`) in a 6px box whose middle is where the pen line's was,
  so the page has one kind of line; a 1px line in High Contrast.

Checks: `verify_socialcomments.py` 51 (the light as styled and as painted on
every conversation, the groove as styled and as painted, its sway read where
its line meets its glint, light mode matched to dark, the arrival, the
landing glow, High Contrast); `verify_socialmentions.py` 10 (a mention in the
first conversation reads on the page, 7.63 light and 9.89 dark);
`verify_socialdrawback.py` 23 (the line under the date in the groove's art,
one where something answers the post, none where nothing does).

## 97. Blooby in the spotlight on a desk's first visit (Dec 11)

The owner, Dec 11, of the splash (section 17's THE SPLASH, until then the
Home Screen app's alone): "why no blooby with spotlight on desktop?", then,
offered it once on a first visit to Home: "It should show blooby with
spotlight on first visit on desktop."

- **A person's first visit to Home in a desk's browser** plays the
  first-time show once: the word writing itself in the dark, the lamp, the
  light on Blooby, his jump, the wink. A desk is a browser with a mouse
  (`(hover: hover) and (pointer: fine)`); Home says so on the head's
  `splash-boot.js` tag (`data-home`), so a shared link to a drawing never
  waits behind the show; "first" is the browser's `blooby.splash.v1`, which
  the show sets as it goes.
- **A click or a key skips it**, as in the app, and that is remembered too.
- **Never on a phone's tab, never on another page first, never for
  automation** (navigator.webdriver) unless it asks
  (`window.__bloobySplashDesk`); the app, once a launch, and the replay link
  (`?splash=again`) are as they were.

Checks: `verify_socialapp.py` 20 (a person's first visit, its going and
being remembered across tabs, the skip, Home only, a phone, automation and
asking); section 8's rows as before.

## 98. The bell: one shape, a solid clapper (Dec 11)

The owner, Dec 11, with a phone screenshot of the bell at the top right of
Home: "Show me some slightly different bells"; of the four (now, A tidier,
B one shape, C ringing), "I like B, but the tongue/clapper could be better.
Don't you think? Show me a couple"; then "All yes" to the clapper mock's 2.

- **One shape.** The bell is one line that closes on itself: up its side,
  over, down, and back along its lip, the lip turned under at each end in a
  soft round foot. Its lip had been a second line laid across its feet, its
  two ends past its sides.
- **A solid clapper.** A half-moon, its flat side up, hanging clear of the
  rim by 0.74 units (0.8px at the top's 26px). It had been an open smile with
  its ends on the rim, which read as a little cup.
- The pen's line (2.1), the stem, the dot and the inks are as they were; the
  drawing is centred in its box (the old one sat 0.3 units low), so it
  stands a third of a pixel higher, and the dot moves up with it. On Activity's own page the body fills (`.bell-body`);
  the clapper (`.bell-clap`) is solid in both.

Checks: `verify_icons.py` THE BELL (one closed line and no second line
across its feet, the clapper solid and clear of the rim, the body filled on
Activity's page only; the old bell read first as the instrument's known
answer); `verify_socialactivity.py` 1 reads filled off the bell's body.

## 99. The composer, the drawing first (Dec 11)

The owner's "I like 1A", Dec 11, to the "Drawing first" mock, which came
from the review "Blooby, walked by six people": the purple pencil (Make)
opened "Say something…", the canvas a second tap at the foot. Of three ways
(now; A, the composer with the drawing first; B, the Pad at once), 1A.

- **Make still opens the composer** (Nov 14), calm as it opens (Nov 20).
- **Draw and Flip lead it as two equal cards**, Make's own doors (Nov 11:
  the Pad and Flip are siblings, so neither leads), under its top and over
  the words: each its pen icon on the tint, its name, and the one line that
  says what it makes. Yours stays at the foot with the characters left.
- **They follow the chips' rules**, being the same openers
  (`data-compose-open`): drawing back, only the editor that draws back on
  it; editing a post, neither.
- **With a drawing attached they step aside**: a post holds one, and Edit
  drawing and Remove are its own. Removed, they come back.
- Signed out, the same cards, with no face and no Yours.

Checks: `verify_composer.py` 3 (the cards where they are painted: two,
Draw and Flip, equal, side by side, under the top and over the words; Yours
and the count at the foot), 4 (with a drawing attached the openers step
aside and Yours says a post holds one) and 13 (signed out, the same two);
`verify_socialposts.py` 2 (gone while a drawing is attached, back after
Remove).

## 100. Draw back, Done, Post (Dec 11)

The owner's 2A, Dec 11, to the same mock: "when answering in a drawing, it
should be A: Draw back, Done, Post (three taps, with the start speed and Wrap
as lines under the drawing)". It was five: Draw back, Done, Add, the Post
sheet's Add to post, then Post draw-back.

- **Done hands it back.** Drawing back, the Pad's Done (and Add, on either
  editor; Flip has no Done) hands the drawing straight to the composer,
  without the editor's Post sheet (Skribl's `lib/postsheet.js` press,
  `editor_compose.js` doneHandsBack). The Pad's take is left as it stood
  while the editor goes, so nothing changes under the finger, and ends out
  of sight, without its "Saved" toast, when the drawing is laid in again.
- **Asked for by the composer**, with the underlay's `lines`
  (`lib/composehost.js`): a host that does not say the sheet's choices
  under the drawing keeps the sheet, and so does a letter written back.
- **Two lines under the drawing**, after "Anyone can draw back · Change",
  in its look (15px, the second ink, Change in the small violet words, the
  whole line a 44px button, their words under its words, 46px apart):
  "Viewers start at Auto · Change" (the Pad's; Flip asks none) and "Before
  Play: the finished drawing · Change". The words are the editor's, sent
  with the drawing (`lines` on done): Auto, As drawn, Fit or a rate; the
  finished drawing, the drawing at 0:12, page 3 of 8, or wrapping paper.
- **Change opens the editor's own Post sheet** on the drawing (the
  overlay's `sheet`, as Wrap it again does), every control in it; Add to
  post brings the drawing back and the line says what was chosen. The sheet
  opens once the Pad's canvas holds the drawing again (`baseReadyNow`): it
  opened on the paper alone before, Wrap it again's too.
- **The site keeps the wrap** (`drawback.py` `_wrapped`): it was left out
  of the joined drawing, so a wrapped draw-back's card showed its wrap and
  the drawing never did. A moment of his is hers and his up to it (her
  points on), a Flip's page the same page, a paper as sent, its picture kept
  beside the post; a moment that is not the end of a line of his is no wrap,
  never a refusal. Flip sends its paper while drawing back too, as the Pad
  always did, and its draw-back's card is the wrap (the page chosen, the
  paper over it; `flip.js` dbFlat), and its sheet shows her page under his
  line, as the Pad's shows the two.
- Posts of your own keep the sheet: Post as art, the gallery's tick and the
  rest are asked there.

Checks: `verify_socialdrawback.py` 25 (Done hands back, the sheet never
opened, nothing said; the three lines as painted; Change opens the Pad's
sheet on both hands, the take ended quietly; Fit and a moment come back as
lines; posted at Fit, resting on the moment, her 726 points on; on Flip, Add
hands back, one line, its sheet on her page, page 4 and then kraft paper,
the card on page 4 and then kraft; a paper and its picture kept through the
site's way in, a moment mid-line posted unwrapped), and 4 (the whole way, in
three taps); `verify_socialletters.py` 14 (a letter written back keeps its
sheet).

## 101. The answered moment (Dec 11)

The owner's picks, Dec 11, to the "answered moment" mock (claude.ai artifact
K6Xzv93NiEprmQrPETJxRE): the draw-back's row, A; the chain's quiet row, yes.

- **A draw-back plays in place.** Its row is as calm as ever, with a play
  button over its small picture (the picture is the button, 52px; its mark
  the mock's, a 26px disc of the night ink at 72% ringed in white, a white
  play). A tap opens the draw-back's own card under the row, from the words'
  edge, Home's player (`posts.cards`, read for the newest 24 draw-back rows),
  and plays it, hers then theirs; the mark goes while it is open. Another
  tap folds it and stops it; so does the row scrolled away, once it has been
  seen, the rows on the screen kept where they were (`social/static/activity.js`).
  Opened at the screen's foot, it comes into view. Under Reduce Motion it
  fades where it stands. The rest of the row opens the draw-back's page.
- **A chain is heard by everyone earlier in it.** Somebody drawing back on a
  draw-back two or more steps below a post of yours: "Kit drew back on the
  chain you started" where your post began it, "...on the chain you're in"
  where it is a draw-back of yours; one row a chain since you last looked
  ("Kit and 3 others ...", the newest in front), one row a chain before, Draw
  back's pen on the faces, opening the newest. Read from the draw-backs
  themselves, a recursive read down from your posts (`activity._chains`),
  nothing kept: by every row's rules all the way down (nobody a block either
  way, a takedown or a mute hides; nothing taken down or hidden by the maker
  of what it answers; nothing under a post you quieted). The one drawn on has
  their own row and nudge, and no chain row for it.
- **Quiet.** A chain never lights the dot, the bell's nor the desk rail's,
  and never nudges (`push.switches_of`).

Checks: `verify_socialdrawback.py` 26 (the chain's rows for who began it and
a hand in the middle, never twice, cut by a block and by a hidden draw-back;
quiet: no dot, no rail dot, no nudge; the play button over the picture, the
card from the words' edge playing and folding, opened at the screen's foot,
folded scrolled away with the screen kept, a fade under Reduce Motion).


## 102. Bringing a friend: three invites each (Dec 11)

The owner's picks, Dec 11, to the invites mock (claude.ai artifact
J3v4pscR5iM7G5HhQwW6qe): A, each member has a few invites; three each.

- **Invite a friend, first on a member's Settings.** "You have 3 invites.
  Each link works once, for 14 days, and says it's from you." and Make an
  invite link (`POST /you/invite`): the owner's own kind of link
  (once, 14 days), shown once in the card to copy; each link still waiting
  with Take back (`/you/invite/<invite_id>/back`: it stops working,
  and the invite comes back); "Lou Grant joined with one of yours" for each
  who did (nobody taken down, nobody across a block). The site's owner has
  Invites instead, and no card.
- **Three held at most** (`accounts.MEMBER_INVITES`): a link waiting, or one
  somebody joined with, holds one; a link that ran out unused, or was taken
  back by the member or the owner, gives it back. Written first, then
  counted (security.over's rule): two made at the very same instant are
  never both let past three. The try is also under the owner's own limit on
  links a while (`invite-make`).
- **The join page names who sent it.** `/join/check` answers with the
  maker's name (`by`), and the page says "Theo Lane invited you." over the
  welcome, the lede then without "You're invited." (`passkey.js`, as text).
  A link made at the command line names nobody.
- **The owner sees every one** on Invites, a member's as "Invite link from
  @theo", and takes back any unused one there.
- **A member who is taken down loses theirs**: their links stop working
  (`accounts._find_invite`), and they make no new one; undone, the links
  work again. "Help someone back in" stays the owner's alone.

Checks: `verify_socialauth.py` 19 (the card first, its words; a link shown
once, 14 days, never shown again, on the owner's Invites from its maker; the
join page naming him, a command-line link naming nobody; joined, the line;
Take back stopping the link; three at most, asked anyway nothing made;
another member unable to take one back, the owner able; taken down, the
links stopped and nothing made, undone, working again; two at the very same
instant never past three); `verify_socialsettings.py` 1 (Theme first for the
owner, the panel after Invite a friend for a member); `verify_socialpush.py` 7
(Notifications right under Theme, wherever Theme is).

## 103. The front door's first second (Dec 11)

The owner's pick, Dec 11, to the door mock (claude.ai artifact
Pa322CPLKLJYMZWSCiCnya): A, start where Blooby begins.

- **The card starts drawn.** Blooby's card is a Flip whose first page is
  the card's frame (eight seconds of it); `hello.js` seeks to his first
  page's start on the player's own clock, read from the same plan the player
  times a Flip by (`SkriblHold.plan`, the payload's own fps and loop), and
  plays from there: he draws himself over the frame, whole in about four
  seconds, then waves. Under Reduce Motion it rests finished, as before. The
  sign-in page's desk card is the same script.

Checks: `verify_social.py` 4 (the first read on the clock at his first
page's start, the frame already whole, his purple coming in).

## 104. Four small fixes, and nothing said inside a post (Dec 11)

The owner's yes to all four of the fixes mock (claude.ai artifact
7MfQroucfpW4BhAbfGJNzQ), and "say nothing inside a post":

- **The join page with no link** (`/join`, nothing after the #):
  "Blooby is invite-only for now", that a friend on Blooby can send a link,
  and that looking around and making a drawing are for everyone; Look around
  and Sign in (`join.html` `[data-link-none]`, `passkey.js`).
- **The Gallery's line:** "Everyone's art. Tap one to watch it come alive."
- **The end of Flows** from Moving or Following: "That's every drawing in
  Moving for now.", Keep watching: Everyone, then Back to Home; from
  Everyone, as it was (`watch.html`).
- **An empty face on a person's page:** their initial, sized to the disc,
  as cards show it; your own keeps "Add your face".
- **"Draft loaded"** is no longer said when a post hands the Pad its drawing
  back; a draft or a file opened in the Pad still says it.

Checks: `verify_socialauth.py` 3, `verify_social.py` 5,
`verify_socialposts.py` 30, `verify_socialprofile.py` 4, `verify_compose.py`.

## 105. A drawing in a comment, in three taps (Dec 12)

The owner's yes, Dec 12 ("Yes on draw in comment"), to the mock (claude.ai
artifact 3ugY3gcvHaAtckNtKAJ8rC): answering in a drawing in the comments goes
the way Draw back does, Draw, Done, Post.

- **Done hands it straight back.** The comment box's editors ask for it
  (`comments.py`: the Pad and Flip at `compose=1&lines=1&into=comment`;
  Skribl's `skribl/routes.py` `_composing_for`): the Pad's Done, and Flip's
  Add, put the drawing in the box at once, without the Post sheet.
- **The sheet's two choices are lines under the drawing**, as under a
  draw-back in the composer: "Viewers start at Auto · Change" (the Pad's;
  Flip has no speed row) and "Before Play: the finished drawing · Change",
  in the editor's own words (`comments.js`, `_comments.html` `[data-cm-shows]`),
  from the drawing's own left edge (social.css `.cm-shows`). "· Change"
  keeps to the word before it, so a line that wraps never leaves Change alone.
- **A Change opens the editor's own sheet** on the drawing (the overlay's
  `sheet`); what is chosen there comes back with the drawing and the line
  says it ("the drawing at 0:12", "Fit").
- **Inside a comment the sheet says comment:** "Add to your comment", "It
  goes in your comment, and plays there", its button "Add to comment", and
  the editor's own Add "Add to comment".
- Edit drawing and Remove stay where they were. A post of your own, from
  Home's composer, keeps its sheet.

Checks: `verify_socialcomments.py` 54 (Done straight back with the two lines;
a Change under Before Play opening the sheet that says comment, no gallery
tick, the first line chosen and said; a Change under Viewers start, Fit
chosen and said, the comment posted carrying both; Flip's Add straight back
with its one line; Home's composer asking nothing of the kind), and 14 and
21 (the drawing answer, by three taps).

## 106. The nib, with the words beside (Dec 12)

The owner, with a screenshot of the Pad's pen button: "why doesn't it say
flip or draw next to the icon? It looks like there's room. Also, if you want
it big for the button, why not use the pen nib with purple ink under it like
screenshot". Mocked beside now and the earlier pencil; the owner's "Yes, the
nib with the words beside".

- **Draw is the Pad's own nib.** The fountain-pen nib the Pad's pen button
  paints (`lib/penswoosh.js`, THE NIB), drawn as an SVG from its own numbers:
  turned as the button turns it, the tip dipped in Skribl purple, the ink up
  the slit into the hole, and the line it has just drawn trailing off the
  tip. **Flip is a book to match:** paper pages, and on them, in the same
  purple, a ball and the trail it came by.
- **One drawing, everywhere Draw and Flip appear**
  (`skribl/templates/skribl/_skribl_nib.html`): Make's two cards, the
  composer's, a comment's Draw and Flip, and the switch between the editors.
  The nib's body and the book's edge take the ink of the word beside them.
- **On Make's cards the name sits beside its tile**, on the tile's middle,
  and the line that says what it makes under both: each card 28px shorter
  (158px on a phone, 139 on a desk). The nib is in the page's ink on the tint,
  11.5:1 in dark and 14.1:1 in light; its purple line 3.0:1 and 3.4:1, the
  pen button's own ink on its own tile.
- **It draws itself as the sheet rises:** the line draws toward the tip and
  the nib rides at its head, as a pen draws; Flip's trail shows and its ball
  lands. Under Reduce Motion both are simply there.

Checks: `verify_icons.py` THE NIB (the drawing the pen button's, part by
part; the book; every place drawing the one partial, no copy anywhere) and
`verify_social.py` 3 (the doors side by side, each name beside its tile, the
nib in the page's ink, its ride read every frame, still under Reduce Motion).

## 107. Wrapping paper, a line of its own (Dec 12)

The owner: "When I draw a comment I get the new screen, but wrapping paper
default is not there? Should it be? It's there if I hit change on something,
otherwise it's hidden". Mocked beside now as B ("· Wrap it" at the end of
Before Play) and C (a line of its own), claude.ai artifact
HfKkTuqkn2ptJ4Q5voGsbb; the owner's "C for the wrapper".

- **Under a drawing handed straight back** (a comment's Draw and Done, a
  draw-back's Draw back and Done), after Before Play: "Wrapping paper:
  none · Add", the same 44px line as the others.
- **Add opens the editor's sheet already on its papers:** the Wrap row on
  Wrapping paper, the shelf in view, a paper ringed as a tap on Wrapping
  paper rings one. Add to comment (or post) brings it back.
- **With a paper on, the line names it** ("Wrapping paper: Kraft with string
  · Change"; the one you drew, one of yours, a photo) and Before Play steps
  aside: the paper is what shows before Play.
- **Pad and Flip:** one sheet (Skribl's `lib/postsheet.js` `lines()` sends
  `paper`, `onPaper()` opens on the papers), one host message
  (`skribl:compose:sheet` with `on: 'paper'`, `docs/INTEGRATION.md`).

Checks: `verify_socialcomments.py` 55 (the line after Done; Add opening the
sheet on its papers; Kraft named, Before Play aside, posted with the paper)
and 54 (three lines, Flip's two); `verify_socialdrawback.py` 25 (four lines
under a draw-back; Flip's paper from its own line, opened on its papers,
named, Before Play aside).

## 108. The light under each comment, fainter (Dec 12)

The owner, of a post's comments in dark on their phone: "The fade up shows
up too much, maybe less - even fainter?" Mocked beside now (section 96's E1)
as F1 (two-thirds as strong), F2 (half, the same shape) and F3 (half, and
rising half as high), claude.ai artifact 14AT8Du4gDx9u6Fsph9ypW; the
owner's "F3".

- **Half as strong:** `--cm-glow` 3% in dark and 2% in light (6% and 4%
  before), so the two still read the same.
- **Kept down at the line:** the light's oval as wide as the conversation
  and half its height (`radial-gradient(115% 50% at 50% 106%, ...)`, gone
  at 60%), so it lifts the groove and is gone a quarter of the way up,
  out of the comment's words.
- Square, the groove, High Contrast and the landing glow as they were.

Checks: `verify_socialcomments.py` 51 (the token and the oval as styled; as
painted at the middle of a conversation 8px over its foot, no more than
1.03:1 from the page and there in light; none at its side or top; gone a
third of the way up, read with the conversation's own contents hidden).

## 109. The Studio, step 1: your own place, and its door (Dec 12)

The owner's big idea, Dec 12 evening (DECISIONS.md, "The Studio, the
owner's big idea", with their words whole): "We're artists first. We need
to create a world away from the social media part, where artists can be
alone creating art... You're safe from the masses, until you're ready."
Two rounds of mocks, claude.ai artifact 4Rch7pL1nJsSFPZv1ETgp3 (its history
keeps both), each "All yes". This is round one's: C, the easel; a Studio
button by Edit profile, the Drafts tab moving inside; Released staying in
the Studio. Round two's (Release, the sittings, the Pad's way in, room for
100 drafts) come one at a time after it.

**The page, `/studio`** (`social/studio.py`, `studio.html`, `studio.js`):
the signed-in person's own; there is no address for anybody else's, and
signed out it is Sign in and back. Quiet: `hide_nav` (no bar, no rail),
no counts, no bell; the arrow at the top's start goes back where you came
from (social.js, the way back), or to your page; under the head, once,
"Just you in here. Nothing leaves until you release it."

- **The easel:** your draft saved last (Skribl's `list_drafts`, A PERSON'S
  DRAFTS), played by Skribl's own in-post player from its own drawing
  (`SkriblInline.attach`, as the composer plays a draft; its drawing read
  once from Skribl's drafts address), dressed as a post's drawing box (its
  ground the drawing's own, the ring of `--edge` in the drawing's line).
  Its board is the drawing's shape from the first paint, read off the
  draft's own small picture (`studio.aspect`: PNG, JPEG or WebP; 4 / 3 when
  it cannot be read), so nothing moves when the player shapes it; its pill
  "drawn in N sec" (the replay line's own measure, handed as a post's
  listing hands one), the corner's replay time left out so one time is
  said. Under it its title, "Started 3 weeks ago" (the drafts' own words
  for a time), and Keep drawing, to the editor that made it (`?draft=<id>`,
  the editors' own hand-off). On a desk the drawing and its words side by
  side, the words at its foot.
- **Also working on:** the rest of your drafts, newest saved first, on the
  Gallery's wall, each one link to its editor, "Pad · saved 2 hours ago"
  (or Flip) under its title. A heading only when there is something under it.
- **Released:** your art, newest first (your Gallery tab's own read,
  `gallery.person_page`, the eye left out: the Studio shows, it does not
  sort), "Released 3 days ago" under each title; the newest twelve, then
  See all, to the Gallery tab.
- **Start something:** Make's own Draw and Flip, word for word, opening the
  editors themselves. With nothing yet they come first, under the head,
  with one quiet line: "Room for a quick doodle, or a piece that takes
  months."

Its few rules are its own (the page's `<style>`, as the Gallery keeps its
own): everything else is the site's (the wall, the doors, the page head,
the drawing box's tokens), so a change here is this page's alone.

**The door:** on your own page alone, the Studio button beside Edit
profile, with the Pad's nib (sized there, 28px, as each place sizes it).
Your tabs are Posts, Gallery, Likes and Bookmarks: the Drafts tab moved
in, its old address sending you to the Studio (and anybody else to your
page, as before), the four sharing a phone's room evenly.

**What it replaces**, said so nobody restores it by accident: the Drafts
tab (Nov 14), and its tile opening the draft inside a post (the owner's
"All yes", Nov 19). That walk's worry, a draft opened by itself with "no
bar, no way back, its button Post to Skribl", was answered since: at
Blooby's address the Pad and Flip have their way back (section 90) and
their Post is Make's Post sheet (section 86). The composer's "Use one you
made" keeps your drafts, as before.

**Pad and Flip:** shared. A Flip draft hangs on the same wall and opens in
Flip; the easel plays a Flip's pages.

Checks: `verify_studio.py` (the way in and nobody else's, the easel and
its shape, the shelves, empty and partly, See all, Keep drawing opening
it, a desk, every word 4.5:1 and every target 44px, no errors), and
`verify_socialprofile.py` 15 to 17 (four tabs, the Studio's door yours
alone, the old Drafts link to the Studio).

## 110. The Studio, step 2: Release (Dec 12)

Round two's first answer, "Release opens the Post sheet you know, and the
piece moves to Released" (the owner's "All yes", about 6:25 PM; the mocks,
claude.ai artifact 4Rch7pL1nJsSFPZv1ETgp3).

- **Release, beside Keep drawing on the easel,** opens the piece in the
  editor that made it with `&release=1` (`?draft=<id>&release=1`). Once that
  draft is open on the canvas (an editor holding other work asks first, as
  it always does), its Post sheet comes up (lib/savedrafts.js), on Post as
  art, its title filled in from the draft's, Wrap and "Viewers start at"
  there for the artist to set. The address loses both words once read.
- **Posted as art, the draft goes with it, in one step:** the editor names
  the draft it was opened to release (`SkriblSavedDrafts.releasing()`, the
  draft still on the canvas), lib/posttarget.js sends it with the art
  (`"draft"`), and the site lets it go in the same transaction as the post
  (posts.py, through Skribl's new seam `skribl.drop_draft`: the poster's own
  draft only; somebody else's, or one already gone, changes nothing). So the
  piece is in one place, never both and never neither: it opens on its post,
  leaves Working on, and is first under Released; the next piece takes the
  easel.
- **Add to a post** from that sheet hands the drawing to Make as before, and
  the draft stays in Working on: a post with words is a conversation, not a
  release, and nothing is let go until something is posted.
- **Where the Pad posts to Skribl alone** (an address the site is not at the
  top of: the demo's own name), its own Post sheet opens instead, and the
  draft stays. (This and Add to a post's are read in the code, not checked
  by a suite: neither path sends the draft.)

**Pad and Flip:** shared (savedrafts.js and posttarget.js are both editors').

Checks: `verify_studio.py` 10 (Release opens the Pad with the sheet up on
Post as art and the title; a Flip piece's in Flip; posted, the draft gone,
the one before it on the easel, it first under Released; Ben's art naming
Fay's draft leaves it), `verify_hostseams.py` (drop_draft: the person's
own, True and gone; somebody else's or none, False and nothing changes; it
flushes and never commits; a documented name).

## 111. The Studio, step 4: the sittings (Dec 12)

Round two's "over 3 weeks, in the chip" (A, the owner's "All yes"), with
round one's lines under each piece ("9 sittings · 4 hr 12 min").

- **The Pad keeps when each take began** (app.js `takes`, `{at, from}`: the
  wall clock at the take's start, and its first point). A fresh drawing's
  first take starts the list; Keep drawing adds one; a take undone goes with
  its points. The drawing carries them (serializeSkribl's `takes`), and so
  does its autosave, so a reload keeps them.
- **A sitting** is a run of takes with no more than 30 minutes between one's
  end and the next's start (`validation.SITTING_GAP_MS`); points from before
  the first take known (a drawing begun before takes were kept) are one
  sitting more. **Over** runs from the first take's start to the last one's
  end.
- **A draft keeps its times; a post never does.** A draft's line is read
  when it is saved (skribl_drafts.line_json, migration b8e2f5c1a904:
  drawn, sittings, over), so the Studio says it without reading the drawing.
  Posting counts the takes into the post's line (sittings, over) and lets
  the times go before anything is stored, beside where a photo was taken
  and a file's name (creation.py, "what a post must not carry"): nobody can
  read when somebody drew.
- **The Studio says it:** a tile "3 sittings · 52 min" (one: "1 sitting");
  the easel "Started 3 weeks ago · 9 sittings" and its pill. A Flip, and a
  draft saved before, say what they did ("Flip · saved 2 days ago").
- **The player says it**, from two days on: the pill "drawn in 4 hr 12 min,
  over 3 weeks" (lib/replayline.js `madeOver`: days, then weeks, months,
  years), and the line under a drawing "Drawn in 4 hr 12 min over 3 weeks ·
  watching at 8×", on a post and on its link page.

**Pad and Flip:** Flip next. A Flip says its pages, not its time, and keeps
no takes yet. (Built Dec 19, section 139: a Flip keeps its sittings.)

Checks: `verify_studio.py` 11 (the real Pad keeps two takes, in the drawing
and its autosave; a draft made over three weeks says "3 sittings" on the
easel and its pill "drawn in 27 sec, over 3 weeks", one sitting on its
tile; posted, its line has the count and the span, the drawing stored and
the drawing anybody can fetch hold no takes, the pill on a card and the line
on its page say it); `verify_hostseams.py` (a draft's line in the list);
`verify_migrations.py` (the revision pinned); `verify_inline.py` (the
player's cost, raised by what this adds).

## 112. The Studio, step 3: the Pad's way in (Dec 12)

Round two's "The Library tile becomes Studio" (A, the owner's "All yes"),
then, asked whether Safari at blooby.app goes the same way ("Should the
Pad's "Your page" tile (Safari, blooby.app) become Studio too? My pick:
yes"), the owner's "Yes to you" (9:48 PM).

- **Signed in at the site's address** (`SKRIBL_SOCIAL_HOME_HOSTS`,
  blooby.app), the Pad's and Flip's ☰ has Studio where its Library was:
  "Studio", the Pad's own nib for its icon (the Studio door's, by Edit
  profile), "Your Studio" aloud, to `/studio`. In Skribl's own app
  (the Home Screen icon, where the brand resolver is not asked) as in a
  browser, where it stands over section 90's "Your page".
- **Signed out**, and at every other address (the demo's own name among
  them), the tile is as it was: Skribl's Library in Skribl's own app,
  section 90's "Your page" in a browser at blooby.app.
- **Through a seam any host has** (`skribl.set_studio`,
  skribl/studiolink.py; docs/INTEGRATION.md "Your Studio on Skribl's
  menu"): asked per request on the Pad's and Flip's own pages, never in a
  composer; it answers None or `{"href"}`, a path on the site, and a wrong
  answer raises. The site's answer is `app.py` `_site_studio`. Skribl knows
  no host's Studio: it is told, and works without one.
- **The way back:** the Studio's arrow is the browser's own Back while you
  came from a page of this address (social.js, the way back), so it goes
  back to the Pad, drawing kept, as a step back from any page the ☰ opens.

**Pad and Flip:** shared. One menu partial (`_skribl_menu.html`) for both
editors, the same tile in each, each with the id it always gave it.

Checks: `verify_studio.py` 12 (signed in, the tile in the app, in a browser
and on Flip; signed out, as it was in both; a tap into the Studio and its
arrow back to the Pad); `verify_hostseams.py` (the seam: None byte for byte,
an answer on both editors and in the app, over a brand's own place, never
asked in a composer, six wrong answers, one not callable).

## 113. Your face's pen (Dec 12)

The owner, from their phone, with a screenshot of their profile and one of
another app's Edit profile (a camera badge on the photo): "Let's use an icon
attached to profile image? That way Change my face doesn't need a button so
edit profile, studio and share fit on one line". The mock (the Studio mocks'
face.html): A the pen, B the Pad's nib; and the whole face its target. "All
yes".

- **On your own page, once you have a face**, Change my face is a round pen
  on the face's lower right, its middle on the ring at 45 degrees
  (`profile.html` `.face-pen`, social.css YOUR FACE'S PEN): the pen the
  empty circle wears before there is a face, in the second button's dress
  (Share's), cut into the face's own halo. 44px to a finger, named "Change
  my face", opening Your face as the row's button did; the whole face is
  its target too (its `::before`, the face's own circle). The circle is your
  face's one door, before you have a face and after.
- **The row** is Edit profile, Studio and Share, one line on a phone (297px
  on a 402px one; 320 in the face CI draws with), and the gear after them
  on a desk.
- **Nobody else** sees a pen on your face, and your face is no button on
  their screen.

Checks: `verify_socialprofile.py` 23 (the pen: 44px, named, the sheet's,
on the ring at 45 degrees and painted there, phone and desk; the whole face
its target; the row on one line without the face; none of it for a
visitor; a finger in the middle of the face opens Your face), and the row
rows of `verify_socialprofile.py` and `verify_socialsettings.py`, which no
longer find the face in your row.

## 114. The Studio wears Blooby's bar (Dec 13)

The map's third answer ("Yes", 6:24 AM; DECISIONS.md, "The map's four
answers"): the Studio is plainly part of Blooby and never a dead end. It is
no longer a focused page (`studio.py` without `hide_nav`): Blooby's bar
along the bottom on a phone, the rail at the side on a desk, as on every
page of the site. Inside it stays artist-only: no feed, no counts, no bell
nor letters at its top, only the arrow back where you came from, and
nothing in it seen until it is released. Its own rule for a focused page's
top went with the focus. Make's sheet comes with the bar; its script leaves
the Studio's own tiles alone (`compose.js`), so a work in progress opens in
its editor, never in a post.

Checks: `verify_studio.py` 3 (the bar painted, with its tabs; no bell nor
letters; the arrow back).

## 115. Watching the sittings (Dec 13)

The map's fourth answer ("Yes", 6:29 AM; round four's A, as mocked): a
piece made over weeks shows where each sitting began, so you can watch it
come alive sitting by sitting.

- **What a post keeps**: where each sitting after the first began, as places
  in the replay (its line's `begins`, ms at 1x on the replay's own clock,
  `validation._play_times`, the clock its `play` is measured on), never a
  time. Still nothing of when anybody drew.
- **The strip breaks there like chapters** (`lib/replayline.js` scrub): each
  sitting a piece of the track with the bar's own round ends, the page
  showing through between them; nothing snaps to one (the owner's "exact
  control"). Under a post on its own page, on the drawing's link page and
  in its full screen, and in the Pad's own replay, which works its sittings
  out from its takes by the same rule (`editor_draft.js` sittingStarts).
- **Which one you are watching**: "sitting 4 of 9" between the link page's
  two clocks, in their own ink, and in the bubble while you scrub.
- **Not on a card in a feed**: there the line is a hairline, and the pill
  already says "over 3 weeks". Not for Flip yet: a Flip keeps no sittings.
  (A Flip keeps them since Dec 19, section 139, and its strip has no breaks:
  its pages play in their order, not the order they were drawn in.)
- **The Studio's easel** shows the same once it has the line under it, with
  the one Studio's player.

Checks: `verify_studio.py` 13 (the line keeps the places and no times; the
breaks open on a post's own page; the words between the clocks and in the
bubble; the Pad's replay breaks at the same places, to a thousandth; a
drawing of one sitting as it was).

## 116. One Studio: the shelf (Dec 13)

The one Studio's second answer ("Yes"; DECISIONS.md, "One Studio: the
owner's answers"), and what its table said just happens:

- **Everything released**, newest first, a page of 24 at a time with the
  site's own Load more (`studio.py` /studio/more, `_studio_tiles.html`,
  `studio.js`). The Library's list, every posted drawing, is here now; no
  See all goes off to the Gallery tab.
- **The eye** on each released piece, the Gallery tab's own
  (`_gallery.html` eye_button, eye_words; `eye.js`): one tap hides it from
  the Gallery, and a hidden one fades and says Hidden; another brings it
  back.
- **The search**, past twelve pieces: the Gallery's own field under the
  head, "Find a piece by its name or words" (`?q=`). It finds by a piece's
  name and, since Dec 29 (the owner's "All yes": "let the Studio's search
  look through your words"), by what is written on the back of it, just for
  you or not, whatever the capitals and the accents, in progress and released
  alike; one found by its words has the line that says them in its own line's
  place. While it finds, Start something steps aside, and when nothing says
  that it says so once, with Show everything.

Checks: `verify_studio.py` 5 (everything released and Load more; the eye,
told to the site and back; the field past twelve pieces; finding by name,
and nothing found) and `verify_findbloob.py` 10 (finding by words).

## 117. One Studio: the player (Dec 13)

The one Studio's first answer ("Yes", made friendlier after the owner's
question about scrolling on a phone; DECISIONS.md, "One Studio, the
player"):

- **On a phone**, a released piece grows out of its tile into a sheet and
  plays there, with the line its own page has (`studio.py`
  /studio/piece/<kind>/<key>, `_studio_piece.html`, `studio.js`). Swipe sideways for the next on the
  shelf; swipe down, the grip or Escape, and it shrinks back into its own
  tile. Reduce Motion: it fades in and out where it is.
- **On a desk**, with work on the easel, the easel is the stage beside the
  shelf (sticky); a released piece fades in there and plays, its finished
  picture held until it draws itself, its tile "Playing now", the arrow keys
  step through, and "Back to your work in progress" brings the easel back.
  With nothing on the easel, the sheet stands in the middle.
- **Every move glides** (a bug fixed Dec 13, found filming the easel's
  mock): the shrink had landed in its tile in one frame, and the stage's
  piece popped in, because each was put on the page and told where to go in
  the same instant. `verify_studio` 14 asks each move, two frames after it
  starts, whether it is under way, in a page that does not read it on every
  frame (that reading had made the snap glide under test).
- Its words: its title, "Released … · in your Gallery" (or "not in your
  Gallery", or "link only"), Open its page and Copy link.

Checks: `verify_studio.py` 7 and 14.

## 118. One Studio: the ⋯ menus, and the Studio signed out too (Dec 13)

The one Studio's third answer ("Yes"; DECISIONS.md, "One Studio, the ⋯
menus"):

- **A piece in progress** has its ⋯ on the easel and on each tile (the
  eye's chip and place): Save as a .skribl file, Rename (Skribl's
  `PATCH /api/drafts/<id>`, its name inside its drawing too) and Delete,
  which asks once.
- **A released piece**, from its player: Edit (a post's own), Share…, Hide
  from your Gallery or Show in your Gallery (its tile's own eye), and Delete,
  which asks once.
- **Signed out**, at Blooby's address, the Pad's and Flip's tile is the
  Studio too, and Skribl's /library opens the Studio.

Checks: `verify_studio.py` 12 and 15; `verify_socialart.py` 11.

## 119. The Pad in Skribl's own icon is Blooby's too (Dec 13)

The owner's answer to the Pad mock's first question, A: "Blooby's Pad, the
same everywhere" (DECISIONS.md, "The Pad, Blooby's everywhere, part A"):

- **At Blooby's address, Skribl's own Home Screen icon** (an icon added
  from the Pad there before, `?app=1`) opens Blooby's Pad, as a browser
  there does: "blooby. pad" and Blooby's hello, the Studio tile, Blooby's
  Gallery, a drawing's link page with "‹ Blooby", the picture a link shows
  saying "blooby.". Skribl's seam gives a host `own_app` for this
  (`skribl/brand.py`, docs/INTEGRATION.md); `app.py` `_site_brand` says it.
- **A door to Blooby** in its ☰, before Settings, since an icon's first
  screen has no ‹: Blooby's own icon, "Blooby", "Home, your page and
  friends", to Home; signed out, "Sign in to Blooby", "For your Studio, and
  to post there", and back to the Pad. Flip's ☰ the same; never in a
  browser, which has its own Back (the seam's `door`).
- **At every other address**, the demo's own name among them, Skribl's
  icon is Skribl's, as it was.

Checks: `verify_hostseams.py` (the seam), `verify_hello.py` (the icon's Pad
and hello at the site's address), `verify_socialart.py` 9, 11, 12 and 14
(its Gallery and Library, its door, its link page, its card).

## 120. The demo's address points to blooby.app (Dec 13)

The Pad mock's table, said yes to with the map's second answer: "The
demo's address points to blooby.app" and "Old drawing links keep working"
(DECISIONS.md, "The Pad, Blooby's everywhere, part C"):

- **At the demo's own address**, in a browser, Skribl's own pages (the top,
  the Pad, Flip, the Library and the Gallery) open the same page at
  blooby.app, the address bar's path and query kept (302).
- **What stays there:** a drawing's link (/s/…) keeps playing where it is;
  Skribl's own app, the old icon, opens as it did (its note is part B); a
  composer's Pad and Skribl's API answer as ever.
- **How:** Skribl's seam `set_moved` (`skribl/moved.py`,
  docs/INTEGRATION.md "Where Skribl moved"), which the site answers at the
  addresses `SKRIBL_SOCIAL_MOVED_HOSTS` names, with the first address
  `SKRIBL_SOCIAL_HOME_HOSTS` names (`app.py` `_site_moved`). Unset, nothing
  moves.

What the owner sets up, once: Render, the service's Environment, add
`SKRIBL_SOCIAL_MOVED_HOSTS=skribl-live-demo.onrender.com`, then let it
deploy. Taking it away again undoes it. **LAST, AND ONLY ONCE BLOOBY.APP
ANSWERS** (section 9, "The move to blooby.app"; found Dec 13: blooby.app
was bought but not yet connected to the service, and this setting would have
sent the Pad to an address that answers nothing).

Checks: `verify_hostseams.py` (the seam), `verify_social.py` section 1 (the
site's answer).

## 121. The old icon's note, and Bring my drawings (Dec 13)

The owner's answer to the Pad mock's second question, made the simplest
for one person ("I'm only user right now"), then "Yes": one note in the old
icon, once, with Bring my drawings (DECISIONS.md, "The Pad, Blooby's
everywhere, part B"):

- **In the old icon** (Skribl's own app at the demo's address, once
  `SKRIBL_SOCIAL_MOVED_HOSTS` names it), the first time it opens: Blooby's
  star, "Skribl lives at blooby.app now", the site's line, what it holds to
  bring (the drawings it posted with their keys, and its drafts), Bring my
  drawings and Not now. Its ☰ has a row that opens the note again.
- **Bring my drawings** packs them (Skribl's `POST /api/moving`: a drawing
  comes only when its key fits) and opens the Studio at blooby.app, where
  you're signed in in Safari (Apple's rule for an icon opening another
  address; not tested here).
- **The Studio asks once:** "From your old Skribl icon", each drawing with
  its picture ("Posted, link only", or "Posted, in the Gallery") and each
  draft ("A draft"); Bring them into my Studio (`POST
  /studio/bring`) makes the drawings yours and puts the drafts with
  your work in progress, as many as fit. Then: "They're in your Studio",
  and the one step left: add Blooby to your Home Screen, then remove the old
  icon. Signed out, the link waits through signing in.
- **Nothing is lost:** the old icon keeps its own copies; a link used once
  asks nothing again; one that ran out says so kindly.

Checks: `verify_studio.py` 16, `verify_hostseams.py` (the note's words).

## 122. Blooby's icon only (Dec 13)

Item 14 of "totally integrated", the owner's "One choice is Blooby's icon
only", and for the Pad's own Add to Home Screen, "I'd pick adding Blooby"
(the mock: words.html; DECISIONS.md, "Blooby's icon only"):

- **Blooby's ☰** has no "Skribl on your Home Screen" row any more, in a tab
  or in Blooby's own app, and the card that sent Blooby's app to Safari for
  Skribl's icon is gone. One icon, one sign-in.
- **The Pad and Flip at blooby.app** link Blooby's own manifest and icon, so
  what Safari adds from them is Blooby, opening on Home. Their ☰'s Add to
  Home Screen says "Open Blooby like an app", its steps "Add Blooby to your
  Home Screen" with Blooby's icon, and the Pad's one-time card "Keep Blooby
  on your Home Screen" (Skribl's seam: the brand's `app`).
- **At the demo's own address**, Skribl's own, as before.

The Pad is two taps from anywhere in Blooby (Make, then Draw), and one from
the Studio (Start something).

Checks: `verify_socialapp.py` 4 and 19, `verify_socialart.py` 11,
`verify_hostseams.py`.

## 123. Blooby on screen, Skribl in the code; How it works both ways (Dec 13)

Items 15 and 16 of "totally integrated", the owner's "Yes, your picks (also
flip how it works too?)", and for what you make, "Question 2, Your pick":
drawing, and flip in Flip (the mock: words.html; DECISIONS.md, "Blooby on
screen, Skribl in the code"):

- **The Pad and Flip at blooby.app say Blooby** wherever they name the app:
  "Blooby Pad · v331" at the foot of the ☰, "Blooby purple", "Blooby's pick"
  and "heard by Blooby" in the music, "This is Blooby Pad" in the little
  book, and How it works throughout.
- **What you make is a drawing**, in Flip a flip: "New drawing", "Start a new
  drawing", "Post your drawing", "Export your flip", "Untitled drawing", and
  the name a new one gets, "Drawing · Dec 13 4:29 PM" ("Flip · …").
- **A drawing's link page** at blooby.app: "made with blooby." at its foot,
  in Blooby's own hand, drawn in as the page opens; "Untitled drawing" for
  one with no name; its tab and its preview say "Blooby Pad".
- **The Studio** says "Untitled drawing" ("Untitled flip") for a piece with
  no name, as the Pad and Flip do; Skribl keeps "Untitled Skribl" as the
  title of one, and that is what is saved.
- **How it works, both ways:** the Pad's is "How the Pad works" and Flip's
  "How Flip works", each ending with "How Blooby works", to Blooby's own
  (Skribl's seam: the brand's `how`); Blooby's names its rows "How the Pad
  works" and "How Flip works".
- **What stays:** the `.skribl` file, so saved files keep opening; the `/s/`
  links; Skribl's name in the code (Skribl's seam: the brand's `label` names
  the app, and `page_words` says the rest); and Skribl at any other address,
  every word as it was.

- **What it teaches is Blooby's too, since Dec 30.** Until then the names
  were Blooby's and the lessons were not: Post was "a link anyone can open",
  a box to tick for "the public gallery" and "the Library's Drafts tab", on
  Blooby, which has none of them; and all thirty-eight of its clips were
  filmed in Skribl standing alone. The owner saw it in the clip of a post
  going up. Now Post says it goes on Blooby, as art or in a post; inside
  what you are writing, that Add puts it in there; and every clip is filmed
  here, by a member who came from the Studio (`skribl/brand.py` `site`,
  `lib/learncard.js` `posting`, `harness/tools/make_help_clips.py`;
  `verify_bloobyhelp.py`).

Nothing left on Blooby's screens that says Skribl, that Cal knows of, but the
name of one of the letterings and "Skribl's hand" beside it on Edit profile: a
drawing opened full screen on Blooby's own pages has Blooby's title (the
post's words or the artist's name), and on one without sound its sound
button steps aside; "This Skribl has no sound" is said only on Skribl's own
Gallery's cards, which blooby.app never shows.

All of this is at the site's home address, `SKRIBL_SOCIAL_HOME_HOSTS`:
blooby.app, once it is connected (section 9, "The move to blooby.app").
Until then the demo's own address is Skribl's, and shows none of it.

Checks: `verify_studio.py` 17, `verify_hostseams.py` (the page's words, the
link page, `how`), `verify_nametab.py` (a date name by either word).

## 124. A, the easel takes any piece (Dec 13)

The owner, at blooby.app on a desk: "I go to studio and click on a draft, it
opens it in blooby. pad. What is the point of the player on the left?" The
easel played the piece saved last and nothing else; every other piece's tile
went straight to its editor. Mocked as A, B and C (the Studio mocks'
easel.html), and the owner's "A on th easel" (DECISIONS.md, "A, the easel
takes any piece"):

- **On a desk** the wall beside the easel is every piece in progress,
  "Working on", newest saved first, the easel's own first, its tile "On the
  easel". A click on a piece puts it on the easel, where it draws itself,
  with its title, "Started … · N sittings", Keep drawing, Release and its ⋯
  (`studio.js` `stage`, from the tile's own data and
  `template[data-studio-work]`); its tile then says "On the easel". It is made
  ready out of sight before the easel turns (its player built, a photo under
  it decoded, its finished picture over it), so the turn is only a swap,
  then the picture is let go as it begins to draw. A released piece still
  plays there with "Playing now", one mark at a time, and Back to your work
  in progress brings back the piece put on the easel last. A click on the
  piece already there plays it again; the arrow keys step through the shelf
  chosen from.
- **On a phone** the easel stays at the top and the wall is the rest, "Also
  working on" (the easel's own tile is hidden there). A tap grows the piece
  into the sheet, as a released piece's does, where it draws itself with
  Keep drawing, Release and its ⋯; swipe sideways for the next piece in
  progress, down to put it back into its tile.
- **A tall piece** is kept to the player's own ceiling, `min(70vh, 640px)`,
  as a released piece is, centred, so Keep drawing stays on the screen.
- **A Flip** goes on the easel the same way and plays its pages; Keep
  drawing opens it in Flip. Nothing changes inside the Pad or Flip.
- A tile's link is still its editor (`?draft=<id>`), for a new tab and with
  no script; it is named for its piece ("Fred, 4 sittings · 3 min"), and
  Keep drawing keeps "Keep drawing Fred in the Pad".

Checks: `verify_studio.py` 18 (and 3, 6, 7, 14, 15 read what A shows).

## 125. A drawing at rest is as sharp as it is (Dec 13)

The owner, with two pictures of Home on their phone, a drawing at rest and
the same drawing after it played: "The resolution on the feed images is poor
compared to what they actually look like. Can that be fixed?", then "Yes" to
a sharp picture for each new post, about 80 KB more a post. At rest a card
showed the drawing's share card, cut back to the drawing: a square drawing is
492 pixels on the card, and a phone shows it about 940, so it was drawn up
twice its size. When it played, the drawing drew itself at the screen's own
size, which is why the second picture was crisp.

- **The editors post a sharp one.** The Pad and Flip post the drawing alone
  beside its card, from the same picture (the wrap's moment and paper
  included), up to 1600 pixels on its long side and never drawn up
  (`thumbnailLarge`, `lib/postedcard.js` `sharp`): a WebP where the browser
  writes one, else a JPEG. Flip draws it at the screen's own sharpness (its
  page at up to twice), not as its 531 x 944 page (`flip.js` `sharpScale`).
  Not for a face, which is shown a few dozen pixels wide.
- **Skribl keeps it beside the drawing, never in it** (`skribl_post_pictures`
  `large`, its own revision), checked as a card is, a photo's place taken off
  it; one that is not fit is dropped and the drawing posted all the same.
  `describe_posts` says `sharp`.
- **A card rests on it whole.** The post's player (`_post.html`; a drawn
  comment's and a letter's too) is told `sharp`, and rests on
  `/s/<id>/poster?w=l` laid on the box itself, the drawing's own shape,
  rather than on the card's crop. Pressing Play changes nothing but that it
  moves. Both hands of a draw-back keep the site's picture of the two.
- **Wrap it again** replaces it with the card; **a draw-back's** joined
  drawing keeps the one its answer was sent with; **Post again** carries the
  first's.
- **A drawing from before** has none, and rests on its card as it did: there
  is nothing to make a sharper picture from without playing it.
- Tiles, faces and Activity's pictures are unchanged: they show the card or
  its small one at their own sizes.

Checks: `verify_socialposts.py` 36 (Home on a 3x phone, as painted),
`verify_createpost.py` 17, `verify_previewcache.py` 7b, `verify_inline.py`,
`verify_sharecard.py`, `verify_rewrap.py`, `verify_socialdrawback.py` 6,
`verify_editpost.py` 5.

## 126. A piece in progress wears a released piece's line (Dec 13)

The owner, in the Studio: "The studio is better, not player has no controls
until released? Why is that?" It was a gap, not a choice: a released piece is
a post and played in a post's player, with the line under it; a piece in
progress played in the draft player, the small one Make previews a drawing
with (mute, loop and a hairline). Then "Yes" to the same line on both.

- **The easel's piece and any piece put on it** wear a released piece's line:
  out of sight until it plays, then under the board at its width (the board
  clips its drawing, so `studio.js` moves the line out from under it once the
  player has it): the scrubber, the speeds, mute, loop and full screen.
- **Its sittings are chapters of the strip** where the Pad kept its takes
  (section 115's chapters, now on the easel as round four's A said): a
  draft's line keeps where each sitting began and the replay's own length
  (`_draft_line`: `begins`, `play`), by the same clock as a post's. A draft
  saved before this keeps no `play`, so it shows no chapters until it is
  saved again.
- **Full screen** opens around it as around a post, its corner the piece's
  name and yours; leaving puts it back filling its board.
- **On a phone** the piece grows into the sheet and plays there, its line
  under it, as a released piece's.

Checks: `verify_studio.py` 19.

## 127. The Home Screen icon is Gw2 (Dec 15)

The owner, after five rounds of icons: "I like gw2 as the icon", then "Yes"
to building it on the Home Screen and in its steps, with the pages and his
face keeping the waving Blooby (DECISIONS.md, "The Home Screen icon is Gw2,
built"):

- **Gw2** is Blooby holding up a bloob: his face over a card he holds by its
  top corners, on it the wordmark "blooby." in its own line with the blush
  period, on the lilac, no star, no shadow. `harness/tools/blooby.py
  home-icon` draws it through the real Pad into the site's files
  (`social/static/blooby-home-*.png`); the pictures the owner chose are filed
  as `docs/brand/blooby-home-icon-*.png`.
- **Where it shows**: the site's manifest and touch icon (what a phone adds
  is Gw2), the Add to Home Screen steps (the icon you will get), the Studio's
  "One last step", and the Pad's and Flip's own Add to Home Screen at
  blooby.app (the brand's `app`, section 122).
- **Where the waving Blooby stays** (`social/static/blooby-icon-*.png`): the
  tab's icon, Blooby in small on the pages (sign in, joining, recovery, the
  kind pages, Activity's and Letters' empty states), his face on his posts
  and his page, the Pad's row to Blooby, push, and a words post's link card.
- **A phone that already has Blooby** keeps the picture it took when he was
  added: remove him and add him again from Safari to see Gw2. Not tested
  here (no iPhone).

Checks: `verify_socialapp.py` 1, 2, 3 and 5, `verify_socialart.py` 11,
`verify_studio.py` 16, `verify_socialfirst.py` 5.

## 128. Deleting an account takes its drafts and drawings too (Dec 16)

The owner's "All yes" (Dec 16) to the review's B01, B: drafts and drawings in
no post go with the account, a copy offered first (DECISIONS.md, "Deleting an
account takes its drafts and drawings, B01 B"):

- **The page counts them** under "What goes, right away and for good", after
  Your posts: "Your drafts in the Studio (N)" (Skribl's `list_drafts`) and
  "Your drawings that aren't in a post (N)" (`gallery.loose_count`: every
  skribl they made, at every visibility, through Skribl's `author_skribls`,
  but a post's, their face, a comment's or a letter's, which go with what
  holds them), each only when there is one (`accounts._what_goes`).
- **A copy first.** "What stays, for now" is "Want a copy of something
  first?", then "Open it in your Studio and export it from the Pad before you
  go. Nothing of yours is left behind.", its button "Open your Studio" (the
  Studio, where the Library went on Dec 13).
- **They go.** `accounts.delete_person` ends with Skribl's `delete_author`
  (docs/INTEGRATION.md, "A person who leaves"; `skribl/leaving.py`), once the
  site's own rows have let go of theirs: every skribl they made, at every
  visibility (the link-only and the private ones, one taken down, any brought
  from the old app), each through `delete_post`'s own steps, their drafts,
  and the papers they drew and kept (not counted on the page: "Nothing of
  yours is left behind" says them).
- **The rules say so**: Privacy's "Your other drawings and drafts stay until
  you delete them in your Library" is now "Your drafts and your drawings that
  aren't in a post go too, and the page that deletes your account counts them
  first and offers you a copy." (`rules.html`; docs/LAWYER-NOTE.md too.)

Checks: `verify_socialauth.py` 10, `verify_hostseams.py` and `verify_seam.py`
("A person who leaves").

## 129. A way back in for a lost passkey (Dec 16)

The owner's "All yes" (Dec 16) to the review's B02, A (DECISIONS.md, "A way
back in for a lost passkey, B02 A"). Until then Sign in said "Lost them all?
Ask us for a one-time link." and gave no way to ask; an admin's Invites
could make one (Help someone back in) for somebody who reached them.

- **Sign in** says "Choose Sign in with a passkey, and your browser can use
  the phone your passkey is on." then "Lost them all? Ask for a one-time
  link", a button in the line's words (44px, the small violet words' ink,
  underlined). It raises a sheet, a report's (`signin.html`'s overlays,
  outside `#main`, which goes inert while a sheet is up): "Ask for a one-time
  link", who makes it and how it works, Your handle (the @ box), "Anything
  that helps us know it's you" (optional, 300 at most), Cancel and Send.
  Sent, it says "Asked" and "Keep an eye out: …", and Done. On a phone's
  keyboard its paper runs down behind it as a comment's sheet's does
  (`wayback.js`, `--ask-kb`).
- **The ask** (`/signin/ask`, `accounts.signin_ask`): the same answer for
  any well-formed handle, `{"asked": true}`, so no answer says who has one;
  kept only for a handle somebody has (`social_way_back_asks`, migration
  `6503c5015f44`), one open ask a person (another changes nothing, its note
  too); three asks an hour from one address (`"way-back"`, security.py).
  No bell, no push.
- **An admin's Invites** lists the asks first, newest first, under "Asking
  for a way back in" ("Make their sign-in link, then send it the way you
  already reach them: never to an address written in an ask."): each its
  name and handle, "Asked 12 min ago" (the server's words; `you.js` leaves a
  `time[data-ago]` alone), what they wrote, then Not now
  (`/invites/asks/<ask_id>/not-now`: the ask goes, nothing made) and Make a
  sign-in link (`/invites/asks/<ask_id>/link`: theirs, shown once as Help
  someone back in shows it; the ask goes). With none, no heading. Settings' Invites
  panel, an admin's, says "2 asking for a way back in." first.
- **An ask goes** when answered, when its person is back in (a passkey's
  sign-in, or their one-time link: `accounts.back_in`), with them
  (`delete_person`, said by the code; the cascade is the net), or after
  `ASK_FOR`, two weeks, as the list is read.
- **Privacy** says what it keeps and for how long (`rules.html`;
  docs/LAWYER-NOTE.md too).

Checks: `verify_socialauth.py` 20 (the whole ask, the same answer, the
limit, Invites and Settings, Make a sign-in link and Not now, back in, with
them; with the cascade off too), 15 (the sheet open and the asks on Invites,
read for contrast, 44px and 16px), 14 (the table and its indexes).

## 130. The names, in one place (Dec 16)

The owner's naming brief (Dec 16): keep **Blooby** as the product's name and
the mascot's through beta, each changeable on its own later, the artwork and
the drawing as they are, and the site easier to know in a tab and a shared
link (DECISIONS.md, "The names, in one place").

**Where they live: `social/brand.py`**, five values, each its own:
`app_name` (the product), `mascot_name` (the character), `public_website`
(what a link's preview names as the site), `tagline` (the homepage's
headline) and `title_suffix` (the homepage's title after the name). Pages
read them through the `brand` global (`brand.app_name`,
`brand.page_title("Gallery")`); the site's Python through
`social.brand.current()`; Skribl's own pages at the site's address through
app.py's brand resolver; the Home Screen app through the manifest. No script
keeps a copy: a nudge's title comes from the server (`push.py`), and its
worker shows what it is sent. **A change needs a deploy, not a build**: the
values are read as the site runs.

**What they make:**
- The homepage (`/`, and `/` at blooby.app, which goes there): its
  tab, "Blooby — Draw, Animate & Share"; one meta description, "Draw on
  Blooby, watch each stroke play back, and make flipbooks to share with
  friends."; Open Graph and Twitter card tags from the same two, og:site_name
  the product and og:url the public website (never an address the site uses:
  links, sign-in, passkeys and the API keep the request's own,
  `security.public_origin`). The same for somebody signed in, at the same
  address. Its visible headline is the tagline, the hand's flourish under its
  last two words, as before.
- Every other page's tab, "<page> — Blooby" ("Gallery — Blooby"), where it was
  "<page> · Blooby". A post's and a comment's own tab and preview still name
  their person first ("Ana Ruiz on Blooby"); a profile's keeps its canonical
  link; a drawing's link keeps its own title, the former name and all.
- The words that name the site on its pages ("Sign in to Blooby", "Back to
  Blooby"), the passkey's prompt, a test nudge, the composer's sign-in words
  on Skribl's pages, and the name those pages wear at blooby.app ("Blooby
  Pad", "How Blooby works").
- The mascot's: "Play Blooby drawing his card" (Home and sign-in), "Say hi to
  Blooby." (the first steps), and his account's name and bio as it is made.

**What a change does not reach** (for its own review): the names drawn into
pictures (the Home Screen icon's "blooby." card, `blooby-home-*.png`; the
wordmark at the top, `_blooby_mark.html`; the splash's and the editors'
drawn hello, `brand/blooby-hello.json`); the mascot's account and bio already
in the database (made once, by first.py); and what people wrote. Internal
names stay: the `blooby` handle, `hiblooby`, file and storage names,
`window.BloobySplash`, and the `.skribl` file format. Two old names stay on
purpose: the Studio's "Bring my drawings" names "the old Skribl icon" (the old
app on people's Home Screens), and the demo's own sign-in stand-in (`app.py`,
`/demo-login`) is Skribl's.

**Client-side navigation:** the pages that change their address without a
load (a profile's tabs, the first steps) keep one title for every state, so
there is nothing to update.

**The name on trial: BloobToob** (the owner's developer notes v3, Dec 16:
"Only one label is being tested"). The full-screen feed is Flows; two more
values in `social/brand.py` say so, `flows_name` ("Flows") and
`flows_preview_name` ("BloobToob"), and `flows_ui(config)` picks between
them for every page of the site (`flows_ui`, from the site's context). The
name on trial shows only where the app's config holds
`BLOOBTOOB_PREVIEW = True`, a Python True and nothing else, set on the app
after it is made and before it answers; it is never read from the
environment, so no setting on a host turns it on, and taking it off needs
nothing else (no table, preference or file holds the name). LIVE SINCE
DEC 16 (the owner: "I want bloobtoob live"): app.py's `create_app()` sets
it, so the site says BloobToob; taking that one line away says Flows again.
- WHAT IT CHANGES: Home's way in at the end of its row and the Gallery's
  beside its title say BloobToob, with a TV for the play (`_icons.html`,
  `tv`, in the set's line); the viewer's tab says "BloobToob — Blooby" and
  its heading for a screen reader BloobToob. The button's name is its word;
  the TV is decoration.
- ITS ADDRESS, SINCE DEC 21 (the owner: "I noticed the address still says
  /flows not /bloobtoob"; from Dec 16 to then it stayed `/flows`): the name's
  own, `/bloobtoob`, and `/flows` and `/watch` land on it (section 146).
- WHAT IT DOES NOT: Following, Everyone and
  Moving, Hot, Watch again, Draw back, who sees what, and signed out (no way
  in on the Gallery; the viewer sends you Home).
- ON A PHONE: "BloobToob" and its TV are 34px wider than Flows and its play.
  From 390 to 449px wide, Home's way in draws its word in the pill's 13px,
  and closer, and its TV at 16px, 4px from the word, its padding on that
  side 6px (the owner, Dec 16: "I think you can fit the tv on the bloobtoob
  button, can't you?", then "yes"), so the pill's three words keep their
  room (8px a side is the floor; a 402px phone keeps 14 in this box's face
  and 8.3 in CI's DejaVu Sans); under 390 the pill takes its own line and the
  way in the next, whole. The Gallery's keeps its TV and its size. Off, Home's row is
  drawn byte for byte as before (`flows_go` in `_follow.html`).

Checks: `verify_brand.py` (one source; the homepage as sent; either name
changed alone; nothing private in a preview; the name on trial only behind
its switch; its fit on a phone in both faces), the site suites' tab rows
(`verify_social`, `verify_socialapp`, `verify_socialposts`,
`verify_socialsearch`), `verify_icons` (the TV).

## 131. One link on your page (Dec 17)

The outside review's B08 and the owner's "All yes" to its mock, A
(https://claude.ai/artifact/TKfhTcUrTvSa85qBkkN2QD; DECISIONS.md, "One link on
your page"): a person's own website or shop, one link, on their page.

**On the page** (`profile.html`, `.prof-link` in `social.css`): its own line
under the bio, or under the counts when there is no bio; Copy link's chain
and the address as it is said, without https:// (`link_shown`), in the
small violet words (`--accent-ink`: 7.5:1 and more on the page in light,
9.8:1 in dark, read off the paint); 44px to a finger, a negative margin
giving the room back so the line sits evenly between the bio and the buttons;
a long address cut with an ellipsis, its name first. It opens in a new tab
straight away (`target="_blank"`, `rel="me nofollow noopener noreferrer
ugc"`), named for a screen reader with "opens in a new tab". Nothing of it
for somebody who blocked them, and nothing without one. Opening the page
fetches nothing from its site: no preview, ever.

**In Edit profile** (`edit.html`): Your link, optional, under About you, a
web address's own field (`type="url"`, its keyboard, `autocomplete="url"`;
the form keeps `novalidate`, so the server says what is wrong), 17px and
52px as Your name (`social.css` gives `input[type="url"]` the text field's
rule). Its words: "Your own website or shop, if you have one. It shows
under your bio." Cleared, the link is gone.

**What is kept** (`accounts.check_link`): always an https:// web address with
a plain name, at most 200 characters (`models.LINK_MAX`). yourname.com is
kept as https://yourname.com, and an http:// address as https://. Refused,
each in its own words, what was typed kept: not a web address ("That
doesn’t look like a web address yet. Try one like yourname.com."), any other
kind of address, javascript:, mailto:, tel: and data: among them ("Only a web
address can go here, one like yourname.com."), and too long ("That’s a
little long: 200 characters at most."). A name with a password or a port
before or after it is refused (https://good.example@elsewhere.example says
one place and opens another), as are an IP address, a name outside a-z,
spaces and hidden characters; a letter outside ASCII after the name is
encoded, as a browser would, and the page shows the address as kept, never
decoded. The example is yourname.com, never a real-looking site's name.

**Reported**: a person's card in Reports says "Their link:" and the address,
as words, never a link to follow (`reports.html`, `.rep-link`), veiled with
the rest when the card is.

**Data.** One nullable column, `social_people.link` (migration
`de6f49b1c068`, on the site's own chain, with its downgrade). It goes with
its row when an account is deleted.

**Pad and Flip:** not touched; the link is the site's.

Checks: `verify_socialprofile.py` 24 (the field; saved through the real form
and shown; http kept as https; six refusals; a visitor and signed out, and
nothing fetched; a long one and no bio; its words and targets from the
paint, light and dark, phone and desk; a block; a report; cleared), and its
reader of fields now reads a web address's field for 16px (section 8).

## 132. Who can comment (Dec 18)

The outside review's B06 and the owner's "Yes to all" to its mock, B
(https://claude.ai/artifact/X9VrKti9BrMENsf535AAjz; DECISIONS.md, "Who can
comment"): her say over who can comment on her post, the third pill beside
who can draw back and who can quote.

    /p/<id>/comment-by  POST {by}: who can comment on her post ("everyone",
                        "follow", "nobody"), hers alone, never on an art
                        post ({ok, by})
    /you/new-posts      POST {which, by}: "comment" now, beside "drawback"
                        and "quote" (section 65)

**Her pill** (`_who.html` `comment_switch`, `_post.html`, `posts.js`): in her
own post's ⋯, between who can draw back and who can quote, "Who can comment":
Everyone, People I follow or Nobody, with one line under it saying what the
choice means ("Anyone on Blooby can comment on this.", "Only people you
follow can comment on this.", "Nobody else can comment on this. The comments
it has stay."). A tap is the change, sent at once (`/p/<id>/comment-by`), as
who can quote's. Only on her own post that takes words: never on an art
post, and nobody else's ⋯ has it. And in Settings' New posts start as,
between the same two (`you.html`, `you.js`; `/you/new-posts` takes "comment"),
kept with the account: every new post of hers starts there (words alone, a
drawing, an older drawing; an art post too, where it waits unseen).

**What the site holds to** (`comments.On.heard`, `posts.comment_open_to`:
`open_to`'s one rule, so its maker always can): a comment or a reply, typed
or drawn, from somebody she doesn't let is refused (403, `comment_by`), and
the box, Reply under each comment and Load more's Reply are not offered
them. People I follow means whom she follows now. The comments it has stay,
and nobody is told.

**Where Say something was** (`_comments.html` `answer_bar`, `.cm-limited` in
`social.css`): for somebody she doesn't let, one quiet line about the post,
never about them: "People Ana follows can comment." or "Comments on this post
are off.", signed out too on Nobody (no sign-in sheet for what signing in
can't open; on People I follow, signed out still has Say something, since she
may follow them once they are in). The secondary words at 15px (7.33:1 on a
phone in light, 10.47:1 in dark; 6.98:1 and 10.12:1 on a desk), as many lines
as it needs, 44px tall at the least, so the bar keeps its height; no face;
Draw back stays. The row's cloud opens nothing for them, on a post's page and
on a comment's own page.

**On her own post's page** (`_who.html` `comment_note`): one quiet line under
the comments' label while it is not Everyone, "Only people you follow can
comment." or "Nobody else can comment.", with Change (44px to a finger),
which opens her ⋯; the line follows the pill without a reload. Nobody else
is shown it.

**Data.** `social_posts.comment_by` and `social_people.new_comment_by`, both
nullable, nothing meaning Everyone (migration `01264d275672`, on the site's
own chain, with its downgrade, which takes the names' index off first and
puts it back after). The signed-in person's snapshot (`security._Snapshot`)
carries `new_comment_by`, as it carries the other two.

**Pad and Flip:** not touched; comments are the site's.

Checks: `verify_socialcomments.py` 56 (twelve rows: the pill's route refused
four ways and on an art post; the site's refusals on People I follow and
Nobody, a reply and a drawing too, hers always, the comments kept; the quiet
line's words, look and paint, signed in and out, a comment's own page too;
whom she follows as ever; Load more; her page's line and Change; her ⋯'s
three pills in order, kept at once, the line following; nobody else's ⋯ and
her art post's; Settings, kept, and three kinds of new post), and
`verify_socialreposts.py` 23, which reads Settings' three pills.

## 133. Search finds posts of words (Dec 18)

The outside review's B13 and the owner's "Yes to all" to its mock, A
(https://claude.ai/artifact/2PTXBPf6hG8YwYr9U1ujPc; DECISIONS.md, "Search
finds posts of words"). Search read every post's words already, but a post
of words alone never showed: a result needed a drawing to be a tile.

    /search?q=<words>&who=posts
                                    See all of the posts: every one that
                                    matches, newest first, Home's own list,
                                    a page of twenty
    /search/more?q=<words>&who=posts[&before=<cursor>]
                                    its next page, as Home's own cards

**On Search** (`gallery.found_posts`, `_people.html` `posts_box`,
`search.html`): between People and the drawings, "Posts" in People's own
heading, two of Home's own cards (`posts.cards`, `_post.html` `post_card`),
newest first, 10px apart as mocked, and See all at the heading's end in
People's own small violet words (16px, 600, 44px: 7.63:1 in light, 9.89:1
in dark) when more than two match. Two, so a row of drawings still starts on
a phone's first screen (675px down in CI's face, of 874). With posts and no
people, the drawings keep their heading; with posts and no drawings, "No
drawings match that." The section comes and goes with the People part as
the box is typed in (explore.js), and its cards work as Home's: their ⋯,
repost, heart and mute, with Home's own scripts and sheets on the page.

**What is found**: a post with no drawing of its own (words alone, a quote
of words among them) whose words, or whose maker's name or @handle, hold
the search, as the drawings are found. A post with a drawing stays a tile
among the drawings. Every rule Home's has: nothing taken down, nobody taken
down, nobody a block hides either way, nobody the viewer muted.

**The box's words**: "Search people, posts and drawings", and before a
search "Find people, posts and drawings." The Gallery's box keeps its own,
"Search people and drawings": the Gallery is art, and finds no posts of
words.

Checks: `verify_socialsearch.py` 14 (the section between People and the
drawings, its two cards newest first, See all; a drawn post a tile, never a
card; nothing taken down, muted or across a block; See all's page, twenty
then Load more; typed in the box; a card's ⋯; its look, light and dark,
phone and desk, and a row of drawings on a phone's first screen; the
Gallery as it was; signed out the same), and section 13 reads the new
words.

## 134. The site, locked (Dec 18)

The owner, Dec 18: "Can we make it so no one can see anything if they go
to blooby app or the render site. I want it to only be a splash screen for
everyone but me." Then "All yes" to the lock mock's four picks
(https://claude.ai/artifact/6XdSdXuH51iRsBuVnHAdzD; DECISIONS.md, "The
site, locked"): the splash with one quiet line, "Coming soon."; only the
owner, signed in, gets in; the Render address sends everyone to blooby.app;
and it turns on by itself once deployed.

**What it shows, what stays open, who passes** (`social/lock.py`): anybody
but the site's admin, signed in (the first person to join, the owner; nobody
else ever becomes one), gets the splash for any page and 403
`{"error": "locked"}` for the API, a `.json` and any post. Members who sign
in see the splash too; nothing of anybody's is touched. Open to anybody:
the sign-in page and its passkey ceremony, the way back in for a lost
passkey (a one-time link's page and ceremony, and the sign-in page's ask
for one), signing out, the files (the app's, Skribl's and the site's own
pictures and code), both apps' manifests and service workers, and
`/healthz`.

**Where and when** (`app.py`, `_site_lock`, `_lock_on`): on wherever
`SKRIBL_SOCIAL_HOME_HOSTS` is set (blooby.app on Render), so it came on with
the deploy, nothing set; `BLOOBY_LOCK=0` (Render, Environment) opens the
site again; `BLOOBY_LOCK=1` locks an app with no address of its own. At the
site's address the lock's check runs before every other check of a
request's. Every other address (the Render one) sends every GET to the same
path and query at blooby.app (302), the owner too, whose passkey works only
there; a post there is refused; `/healthz` answers at every address, as
Render asks it of every deploy. The stand-in at `/host`, an app of its own,
is held by the same verdict (`_lock_stand_in`).

**The page** (`social/templates/social/locked.html`): the Blooby app's
splash, the very markup of every page's (`_splash.html`), playing the first
time's show every load (the word draws itself, the lamp, Blooby's jump, the
period's wink) and resting on its last frame (`splash.js`, THE REST:
nothing lets it go, it waits up to 8 s for its pictures, and under Reduce
Motion it rests still, the light on him in his last pose). Then "Coming
soon." comes up under it (`social.css`, THE SITE, LOCKED): the icon's lilac,
17px, 8.3:1 on the purple it is painted on. No script in the page; with no
script at all, the night and the line. No cache keeps it.

**In Google as "coming soon"** (the owner, Dec 18: "Keep blooby.app in
Google as 'coming soon'"; `social/lock.py` `front`): the front page alone,
the site's address with no path, may be listed: the homepage's title
("Blooby — Draw, Animate & Share"), "Coming soon." before the homepage's
description, its canonical address the public one, the preview's tags the
same (a link in a message reads them too), and Blooby's icon. Every other
address says the name alone and `noindex`. And Blooby at `/favicon.ico`
(`app.py` `_site_favicon`, open locked or not), where some apps and
crawlers look for a site's icon without reading a page.

**In the Home Screen app, a way in** (the owner's "Yes", Dec 18, to the
mock's C there, and only there): a sign-in lasts 30 days and the app has no
address bar, so in the installed app (`navigator.standalone`, or the
standalone display; `splash-boot.js` says `is-app`) the resting splash shows
the mock's small Sign in at the top right, in the line's lilac, 600 15px,
44px to a finger, 11:1 on the night as painted, coming up with the line
(hidden while the show plays, so no key reaches it). Every browser's tab
keeps B, with no Sign in anywhere.

**The owner's pages stay theirs**: Render answers through Cloudflare, and a
cache like it keeps a file by its name for anybody unless told otherwise,
so everything the admin is answered past the lock is told private (public
and s-maxage taken off, a max-age kept) and varies by the cookie.

Checks: `verify_lock.py` (the switch four ways; signed out, every page the
splash and nothing of anybody's in it, the API refused; what stays open; a
member; the owner, the site as it is and private; the Render address; the
owner signing in under the lock, and a lost passkey's link on a new device;
the splash resting on a phone and a desk, the line's ink as painted, a tap
never letting it go, Reduce Motion, no script, the link's preview; in a
browser's tab no Sign in, in the Home Screen app its Sign in as mocked, and
the owner signing in through it; the front page listed as "coming soon",
every other address out; `/favicon.ico` Blooby's icon). The suites that put the site at home run
it unlocked (`BLOOBY_LOCK=0`).

## 135. Letters side by side on a desk (Dec 18)

The Nov 26 desk board (section 46: "NOT BUILT, AND SAID"), shown again on
today's site before it was built (the artifact "Letters side by side on a
desk (W9)", https://claude.ai/artifact/27sQozbjW79HDkNtDaFJYV: the Nov 26
picture, today's two pages, the board, light and dark, measured), and the
owner's "Yes" to all three picks (DECISIONS.md, "Letters side by side on a
desk"): build it; with nothing picked, one quiet line; from 1200px wide.

**From 1200px wide** (`social.css`, LETTERS SIDE BY SIDE): Letters' list in a
column of its own (between 340 and 440px), beside the rail, and beside it the
letters. The list is the one Letters shows (`_letters_side.html`, the same
rows), its head "Letters", Write and "Only the two of you ever see a
letter." (the line closes the list everywhere else). It stays where it is
while a long conversation scrolls, set off by the rail's own edge. Beside
the two of you its rows are Letters' own first page (`/letters/more`),
asked only once the column shows, so a phone and the page's own read pay
nothing for it (`verify_letterpages`' budget).

**Nothing picked** (`/letters`): one quiet line beside the list,
"Pick a letter to open it here." (6.98:1 light, 10.12:1 dark); never the
newest opened by itself, which would open a sealed letter nobody chose to.

**A letter picked** (`/letters/@<handle>`, as before): the list
beside it, their newest row lit in the tint a picked choice wears (1.18 on
the page in light, 1.44 in dark; the name on it 14.1 and 11.5), or the row
the address names (`#l-<letter>`, on a load and on a tap beside it); over
the letters their face, name and @handle, to their page, as a phone's top
says it (the page's heading, "Letters with ...", is still its one heading,
read and not shown; the list is a `nav` whose title is no heading). While a
new letter draws itself, its row says "Watching now" and is no longer new,
then says nothing more (`letters.js`). Each list has its own Load more.

**Narrower, and on every phone**: two pages, as before. A desk from 900px
has Write at the list's head (its top is a phone's, where Write was).

Checks: `verify_socialletters.py` 17 (the board's column, head and quiet
line, nothing lit or opened; the list beside the two of you, the lit row,
the person over it, one heading; Watching now, then nothing, the letter
opened as it plays; the address's row on a load and on a tap; another
person's row; the list staying put; the tint and the line as painted, light
and dark; 1199px and a phone as before; each list's own Load more), and
section 16 reads each list's own Load more.

## 136. Draw back from the full screen (Dec 18)

A post's full screen (`lib/postfull.js`; docs/INTEGRATION.md, "Full screen on
a post") ended a drawing with
no Draw back: the band brought Restart and Play back, then stepped back so
the drawing was seen whole, and the card's two pills hid there (on Dec 4
they sat on the band's four buttons), so answering meant leaving and
finding the pen under the card. Mocked first (the artifact "Draw back from
the full screen (W8)", https://claude.ai/artifact/TrZb4Tv2Avfy1VkSPkhDYd:
today's full screen beside A, Draw back rising alone; B, the pen in the
band; C, Home's two pills; phone and desk, light and dark, cream and Dark
paper, measured), and the owner's "All yes" to A and its second pick
(DECISIONS.md, "Draw back from the full screen").

**At the end, Draw back rises alone** (`posts.js`, `social.css`): the band's
Restart and Play are the end's Watch again, so that pill stays aside in a
full screen, out of a keyboard's way too, and Draw back stands 12px above
the band's scrubber, in the middle, the same pill as on a card (white on
the action's fill 5.33:1 in both themes; the pill against cream paper
4.77:1, against Dark paper 3.60:1). It is measured from the scrubber as the
box or the band changes size. SINCE JAN 1 (the quiet player: `lib/ownink.js`,
`ownink.css`; DECISIONS.md, "The quiet player, built") that is only where
the player's files can't be had: it stands in the corner under the line that
Play and its neighbours leave free, off the drawing, all of it in the
drawing's ink with its words in the paper's color, the one filled thing on
the screen.

**It steps back with the band**: after the full screen's quiet spell
(`lib/chromefade.js`, `.chrome-asleep` on the stage) neither is painted nor
to be pressed, so a finished drawing is still seen whole; the first tap, a
mouse that moves or a key brings both back.

**Pressed**, the full screen leaves first (`skribl:leavefull`, which
`lib/postfull.js` takes from inside the stage as its × does;
docs/INTEGRATION.md), and once the box is a card again the composer opens
drawing back on the post, the Pad (or Flip) over the page with theirs faint
under the pen, as the pen under the card opens it. A desk's real full
screen goes a moment after it is asked and hands the focus back to its
button as it goes, so the editor is opened after that.

**On a post's own page too**: there the bar's lit Draw back says it, so the
pill is put in as the box goes full screen, where the bar is out of sight
under it, and taken out as it comes back (`posts.js` goWhere): the page
itself holds Draw back once, and nothing hidden besides (the first version
hid a pill there, and two older checks met it). A posted Flip plays in the
same full screen and gets the same Draw back. Letters, a comment's drawing
and the Studio have no Draw back, and nothing changes there.

Checks: `verify_socialposts.py` 18 (on a post's own page and from Home on an
iPhone's terms: Draw back alone, in the corner under the line,
over none of the marks beside it, when the drawing ended before and when it
ends there; Watch again not shown; stepping back with the band and the
first tap bringing both back; leaving, both back over the card; pressed, the
full screen gone and the composer drawing back on the post; a desk's real
full screen, gone before the composer is opened, the focus in it; a post
page's full screen opened again at the drawing's end), and
`verify_socialdrawback.py` 7 and 12 hold the post page's said-once end.

## 137. Peel the wrapping with a finger (Dec 18)

A drawing wrapped in paper that comes off by Peel opened only at a tap: the
corner curled away by itself in 1.5 s. Mocked first (the artifact "Peel the
wrapping with a finger (W5)", https://claude.ai/artifact/J6RN1sZYSec3YZFrmkd6c7:
today's tap beside A, the corner turned back at rest and pulled; B, a drag
anywhere on the paper; C, a flat corner found by the finger; phone and desk,
light and dark, measured, with a panel to pull the real paper), and the
owner's "All yes" to A and its two other picks (DECISIONS.md, "Peel the
wrapping with a finger").

**At rest the corner is turned back** on every card whose paper peels (Home,
a profile, a post's page, a drawn comment, a letter, the first visit): Peel's
own first moment, as the Gallery's tile turns it, its foot a fifth of the
drawing's shorter side, never past 64px (47px on a phone's card, 64 on a
desk's). The card is told by its macro (`comes_off`, and the drawing's
`ground`, which is what the fold uncovers: `docs/INTEGRATION.md`, "A paper
that peels, pulled by a finger"). Lift, Slide and Unwrap keep their paper
flat.

**A finger on the corner pulls it** (`lib/wrapopen.js` byHand): the corner
moves with the finger, what it uncovers is the drawing's ground, never the
drawing, and nothing plays while it is held. Only the corner takes the
finger, so Home scrolls from anywhere else on the card, as before. Let go
past a third of the way (or flicked toward the top left) and the box plays:
the paper goes on from where it was held, in the rest of Peel's 1.5 s, and
the drawing begins as soon as it is here, waiting nothing. Short of that it
lies back down in 0.35 s, and nothing plays. A tap anywhere opens it as
before, from the turned corner; a mouse pulls it the same way. Reduce
Motion: the corner still follows the finger; let go, it fades.

Checks: `verify_socialposts.py` 32 (run in `verify_socialposts2.py`), its
item 12 (a card whose paper peels is told so, and the drawing's ground) and
item 17 (at rest the corner turned, the ground at the very corner, nothing
in the middle, the grip taking the paper's tip and the finger itself, a
card whose paper lifts told nothing of it; a swipe up from the middle
scrolling Home, a pull mostly upward from the corner moving the paper and
not the page; let go past a third, the paper on from where it was held and
the drawing playing in the same frame the paper is opened; short, back at
rest and wrapped), and `verify_wrapopen.py` hand on the link page.

## 138. "Drawn in 47 min" on the wrapping (Dec 19)

On a card at rest Play says how long the drawing took ("▶ drawn in 15 sec";
a Flip's "12 pages"), and a wrapped card has the Open tag where Play was, so
the time went with it: only the cards lost it, as the drawing's own page
(its line under the paper) and its Gallery tile say it. Mocked first (the
artifact "Drawn in 47 min on the wrapping (W7)",
https://claude.ai/artifact/VPAPd4H6grXiPoa8SuXLgw: today's cards beside A,
the Open tag says it, and B, a small label of its own; phone and desk, light
and dark, measured), and the owner's "Yes" to A and its two other picks (no
switch for the artist, no colours; DECISIONS.md, "Drawn in 47 min on the
wrapping").

**The Open tag says what Play would say**, after Open and quieter (400 to
Open's 600): "🎀 Open · drawn in 15 sec" on Home, a profile, a post's page,
a drawn comment, a letter and the first visit, whichever way the paper comes
off. The words are the player's own, worked out as for Play (a Flip's pages,
a drawing made over days how long). Where they do not fit the tag's room
(the paper's width, 10px in, and short of a turned corner by 8px) it keeps
the time alone, as Play does ("Open · 1 hr 39 min" on a phone beside the
corner), then Open alone. The card's name said it already, so a screen
reader hears nothing new. The drawing's own page and the Gallery are as they
were.

Checks: `verify_socialposts.py` 32 (run in `verify_socialposts2.py`), item 18:
on a card that lifts, one that peels and a Flip, the tag's words are what the
box's own Play would say, the longest of them the tag itself measures into its
room, quieter than Open; a drawing made slowly (1 hr 18 min) says the time
alone beside its corner on a phone; a plain card as it was. Item 1 reads the
tag's word "Open" alone now.

## 139. The Studio's next bits: the room left, and Flip's sittings (Dec 19)

Two things the Studio's mocks said yes to and left for later (sections 111
and 116), mocked first (the artifact "The Studio's next bits (M4)": the
Studio at 92 and at 100 beside today's, a Flip's tile and pill beside a
Pad's; phone and desk, light and dark, measured), and the owner's "Yes" to
all three picks (DECISIONS.md, "The Studio's next bits").

- **"92 of 100 drafts", from ten short of the limit** (`social/studio.py`
  `room_left`, Skribl's `max_drafts`): quiet at the right end of the shelf's
  heading, on its baseline and its own line, in the page's secondary ink
  (6.98 on the light page, 10.12 on the dark one), 15px; below ninety the
  Studio keeps no counts. The heading's name says it too, "Also working on
  92 of 100 drafts".
- **At the limit**, one line under the heading: "Your Studio is full.
  Release a piece, or delete one, to make room for the next." (a released
  piece's draft goes, so either makes room). A piece deleted in the Studio
  is said at once (studio.js `roomMade`): one fewer, the full line gone
  below the limit, the count gone below ninety.
- **A save past it, from the Pad or Flip, in the same words**: "Your Studio
  is full. Release a piece, or delete one, to make room for this one."
  (`skribl/drafts.py` `full_words`, where the host keeps a Studio for the
  person; elsewhere "Your drafts are full. Delete one to make room for this
  one.", and the same for the drafts a browser keeps, which are in no
  Studio).
- **Flip keeps its sittings, as the Pad does** (`flip.js` `flipTakes`): when
  it was worked on, each take a stretch of work, a new one when something
  Undo can take back is done half an hour and more after the last (a line,
  a fill, a stamp, words, a page made or let go, a move). Opening it,
  playing it or looking at it is no sitting; Clear all pages starts over
  with none, and its Undo brings them back. A Flip begun before its takes
  were kept (before Dec 19) counts that work as one sitting more, its day
  unknown, as the Pad counts the lines before its first take (`{at: 0, end:
  0}` first, put there by the first thing done to it, so opening it still
  changes nothing). Counted by the Pad's own rule
  (`validation.py` `_flip_sittings`). Its tile says "3 sittings · 3 pages",
  the easel "Started 3 weeks ago · 3 sittings" and its pill "3 pages, over 3
  weeks", or "3 pages" where the whole does not fit; posted, the same, the
  post keeping how many and over how long and never when. No breaks on its
  strip: a Flip's pages play in their order, not the order they were drawn
  in, so a break would say something untrue.

**Pad and Flip:** Flip catching up to the Pad; the Pad does not change.

Checks: `verify_studio.py` 20 (below ninety nothing; at 92 the count as
painted, where it sits and its name, light and dark, phone and desk; at 100
the full line, and a save past it refused in the Studio's words; a deletion
said at once, from 100 and from 90) and 21 (the real Flip keeps its takes,
in the drawing and its autosave, and none for opening, playing or looking;
Clear all pages and its Undo; a Flip begun before them, opened, cleared and
drawn on; the rule; the tile, the easel and the pill; a
tall thin Flip keeping its pages; released by Flip's own Post, the line has
the count and the span and no drawing anybody can fetch holds a time);
`verify_clouddrafts.py` (the words elsewhere).

## 140. Blooby says what happened on the kind cards (Dec 19)

His oops and his sleep were drawn with his other poses and never used (FUTURE.md
6l). Mocked first (the artifact "Blooby's oops and sleep (N5)",
https://claude.ai/artifact/5hUXj1PvyWvTowz2QZLfTG: each card today beside it
with his pose, phone and desk, light and dark), and the owner's "All yes" to
its four picks (DECISIONS.md, "Blooby's oops, sleep and question mark").

- **The small kind cards say it in his pose** (`_kind.html`, its `pose`): his
  oops on "Something broke on our side" and "That didn't go through", where
  something went wrong; him asleep on "Sign-in is resting" and "Lots of tries
  from here", where something is resting; his question mark on "That page
  isn't here", "This post isn't here anymore" and "Nobody here by that name",
  as a drawing's own page says "couldn't be found" with it. "Your account is
  deleted" still waves: it is a goodbye.
- **One picture changes, nothing else**: the waving icon's own frame (its
  lilac, no star, his shadow), the same 64px in the same place, saying
  nothing aloud (the words say it all). Each pose is drawn by the real Pad
  from his own strokes (`harness/tools/blooby.py kind`), 192px; his oops,
  wider than he is tall, fitted inside it.
- **The Post sheet, the Pad's and Flip's**: when a post doesn't go, his oops
  stands in the reason card's mark's place, the cheer's opposite; a post the
  person stopped keeps the plain mark.
- **Left for later**: the empty places (Activity's "Nothing new yet", "No
  letters yet") keep his icon; they are Peeking Blooby's (X6).

Checks: `verify_social.py` 11 (each card's picture, read from the page the
site's own `_page` draws; each picture his waving icon's frame, served,
192px, the lilac at its corners and its top middle, him inside it; and
painted on a wrong address's card, light and dark); `verify_postmoment.py`
(the reason: his oops in the mark's place, served; a stopped post's plain
mark, and the next failure his oops again).

## 141. BloobToob in the top bar (Dec 19)

The full-screen feed's way in moves to the top of the page, and the feed
says its own name (the owner: "Should we make bloobtoob just a tv icon in
top area? Then have it open like reels with a bloobtoob label on top instead
of blooby. ?"). Mocked first ("BloobToob in the top bar",
https://claude.ai/artifact/UuNzBYsSKgFhvkbSQamd6R: the real pages, phone and
desk, light and dark, today beside each), and the owner's "All yes" to its
five picks (DECISIONS.md, "BloobToob in the top bar").

- **The TV at the top** of a phone's Home, Gallery and Search, beside the ☰
  (`base.html`, `.top-tv`), for somebody signed in: the bell's size and ink,
  the two sides of the bar mirroring each other, the wordmark in the middle
  with the same room either side. From the Gallery it opens Everyone; from
  Home and Search, what you picked on Home (`watch.py`). The chips at the end
  of Home's row and beside the Gallery's title (section 63's way in) are
  gone: Home's row is the pill alone.
- **A desk's rail**: BloobToob under the Gallery, with the TV (`.tab-tv`). A
  phone's bar keeps its five places.
- **The tip, once** (`social.js`, THE TV'S TIP): the first time the TV shows
  on a phone, "BloobToob lives here now: drawings, one after another." under
  it, in the toast's card, kept on the phone (localStorage) as it shows.
  Taps go through it; it goes at a touch, a key, a scroll or six seconds.
  For people who knew where it was (the owner's yes, Dec 24): it tells of a
  move, so the page writes it only for somebody who joined before the move
  (`brand.py` `tv_tip`, `TV_MOVED`); somebody new has the TV and no tip.
- **Its name at its top**: "bloobtoob." in Blooby's hand
  (`_bloobtoob_mark.html`, blooby.'s own strokes and a new t), after the way
  back, as a page's name is; Flows in words while the name on trial is off.
- **What you are watching**: on a phone (under 640px) one chip at the top
  right, a tap opening Following, Everyone and Moving under it, the one you
  are on ticked (`watch.js`, THE CHIP: a tap elsewhere closes it and does
  nothing more, Esc goes back to the chip, ↑ and ↓ move among the three,
  nothing steps back while it is open). Wider, the pill, on the middle of
  the screen over the drawing's.

Checks: `verify_brand.py` 5 to 7 (the way in both ways of the switch, the
fit on phones and desks in this box's face and CI's, bloobtoob.'s ink on
the way back's line as painted, the tip and the chip in use);
`verify_socialposts.py` 27 and `verify_socialfollow.py` 16.

## 142. Watching: your own replay settings (Dec 19)

N4 in FUTURE.md 6ay, from Settings' "could come later" list (section 14).
Mocked on the real Settings page (phone and desk, light and dark, now beside
each), and the owner's "All yes, build it" to its three picks (DECISIONS.md,
"Watching, your own replay settings").

- **The panel**, on Settings (a place of its own since section 166; it stood
  under Moving on your page; `you.html`, `[data-watching]`): Watching, three rows in Moving's own
  pieces, each a head with its icon (`_icons.html` `speed`, `sound`,
  `play`), the one pill and a line that says what it does. A tap is the
  change (`you.js`, WATCHING); a refused tap puts the pill back and says
  why.
  - **Drawings start at**: Artist's pick, Fit, As drawn. The artist's pick
    stays where everybody starts (the owner: "The author picks the default
    speed"); this is for somebody who always wants the same. A Flip keeps
    its own pace.
  - **Sound**: Off, On. On starts every drawing with sound; a mute in the
    tab is the latest word.
  - **Playing by themselves**: As they open (a drawing's own page,
    BloobToob, a new letter, a drawn answer a page opens at, a face that
    draws itself once), or When I tap, where all of them wait. Home always
    waits for a tap.
- **Kept with the account** (`Person.watch_start`, `watch_sound`,
  `watch_self`, migration `7c41e9a2d5b6`; `/you/watching`), so it
  follows you from a phone to a desk; the first choice of each is kept as
  nothing, as everybody started. The signed-in snapshot reads them once a
  request (`security.py`).
- **Said on `<html>`** (`base.html`, `data-watch-start`, `data-watch-sound`,
  `data-watch-self`), only what is not the default, and nothing for somebody
  signed out. Skribl's player reads the first two there (docs/INTEGRATION.md,
  "Your viewer's own way of watching"); the site's scripts that start a
  drawing by itself read the third (`posts.js`, `watch.js`, `letters.js`,
  `comments.js`, and Skribl's `lib/face.js`). BloobToob's own Fit for a long
  drawing with no pick gives way to the viewer's start.
- **BloobToob under Reduce Motion waits for a tap** (the owner's yes to the
  mock's third question), as a post's own page and a new letter already did.

Checks: `verify_socialwatching.py` (new), each row shown red by breaking its
part.

## 143. Running Blooby, the admins' one page (Dec 20)

Item 19 in FUTURE.md 6ay (the owner, Dec 20: "should there be an admin
dashboard for the sysops?"; Cal's "yes to a small one, not yet the big
kind"). Mocked for real on a test site (phone and desk, light and dark,
Settings now beside A and B;
https://claude.ai/artifact/RJ8Fg68PNtc9YREJJ18FTW), and the owner's "All
yes, build Running Blooby" to its three picks (DECISIONS.md, "Running
Blooby, built").

- **For the admin alone** (`social/running.py`, `/running`):
  anybody else, signed in or not, meets the 404 a missing page gives, as Your
  Reports and Invites do, and sees no panel.
- **In Settings, one panel in the place of Reports' and Invites'** (the
  mock's B; `you.html`, `#runTitle`): it says what needs you there, once,
  with how many ("1 report open · 2 asking for a way back in."), or "Nothing
  needs you."; See how Blooby is running opens the page, which holds both.
- **The page, in Settings' own rows** (the passkeys' `.keys`/`.key`:
  an icon's tile, a line in bold, a quieter line; no new style):
  - **What needs you:** reports open (See, to Your Reports) and asks for a
    way back in, or Invites (Open), always there for inviting people.
  - **Health:** the version live and since when (this process's start, in
    your own zone by `you.js`), whether the site's tables are up to date
    (`social.ready()`, as `/healthz` asks), and how quickly pages answer.
  - **Room:** what the database holds (PostgreSQL's own count, or the SQLite
    file's size). Not against the plan: the page cannot read the host's
    limit (the owner's third pick). AND WHAT TAKES IT UP, SINCE JAN 1 (the
    owner: "How can I tell what takes up most of the room?", and "Yes, put
    the list on the Room card"): each kind of thing, the most of it first,
    how much it takes, and a bar that is its share of the whole, in one
    color, since the longest is the answer. Drawings that have music with
    them are a line of their own, and how many there are; the others, with
    their photos; the pictures Home and the Gallery show; drafts; wrapping
    papers; Bloobs; and everything else last, with whatever is under a
    hundredth of the whole in it. Skribl says what its own things take
    (`skribl.room_taken`, docs/INTEGRATION.md): the database's count of its
    tables, with no drawing opened. Where a database can't say, the card is
    its one line.
  - **Totals:** people, drawings posted (from the site's own posts: the
    site never reads Skribl's rows, and no seam counts them all), posts
    this week, invites used of made. Nothing about any one person.
  - **Switches:** the lock (`BLOOBY_LOCK`, on wherever the site's home
    address is set) and Two hands (`SKRIBL_SOCIAL_TWO_HANDS`), said in words;
    they are switched on the host, not here.
- **How quickly pages answer** (`PACE`, the owner's second pick): every GET
  that answers a page of HTML leaves when it was answered and how many
  milliseconds the server took, nothing else (no address, no person, no
  page's name), kept an hour, five thousand at most; the page says the middle
  and the slowest. Each server process keeps its own. SINCE DEC 23 the
  phone's own count stands under it (section 152).

Checks: `verify_socialsafety.py` (Settings' panel and the page's first row,
the 404s, a figure for how quickly pages answer, what takes up the room,
every word at 4.5:1 and every control 44px on the page), `verify_socialauth.py` (the site names
itself in the panel and the Invites row; the asks counted in the panel).

## 144. Your signed-in devices (Dec 20)

Item 20 in FUTURE.md 6ay (N7 of the ideas on file: "See which phones and
computers are signed in to your account, and sign one out"). Mocked in
Settings itself on a test site (phone and desk, light and dark, now beside
A, B and C; https://claude.ai/artifact/3QdJJzaW5XG8qm8mGbiGAJ), and the
owner's "Yes to all" to its four answers (DECISIONS.md, "Your signed-in
devices, built").

- **Where: Settings' Signing out**, called Signed in since section 166 (the mock's A; `you.html`, `#outTitle`).
  Each phone and computer you're signed in on, in Your passkeys' own rows
  (`.keys`/`.key`, the list marked `.devices`): an icon's tile (a phone, a
  tablet or a computer, `_icons.html`), its name, and a quieter line. This
  one first ("This phone · signed in today"), with no button of its own: the
  wide button under the list signs it out and says so, "Sign out of this
  phone" (tablet, computer). Every other row has a small Sign out that asks
  once ("Sign out of the Windows computer? Coming back there takes your
  passkey.", Sign out there) and comes back to Settings with "Signed out
  there. Coming back takes your passkey." The line under the title counts
  them: "You’re signed in on these 3.", or "...on this phone only."
- **Names made from the browser, no Rename** (the second answer;
  `signins.describe`): what it is (iPhone, iPad, Android phone or tablet,
  Mac, Windows computer, Chromebook, Linux computer) and its browser (Safari,
  Chrome, Edge, Firefox, Opera, Samsung Internet, an app's own browser by its
  name, or the Home Screen app), from what the browser says of itself as it
  signs in. Its page adds what a browser cannot say (`passkey.js`, `here`):
  an iPad whose Safari calls itself a Mac, and a Home Screen app. The
  browser's own words are never kept.
- **What it keeps, and all it keeps** (the third answer; `social_signins`):
  the kind, the device, the browser, and two days, the day it signed in and
  the last day it was used, each in the device's own time where its page
  said its offset from UTC as it signed in. That offset rides in the
  device's own cookie (`z`), never in a row. Never a place, an internet
  address or a time of day.
- **No note in Activity when a new one signs in** (the fourth answer): on the
  Later list, for when strangers can join.
- **How it works.** A row a sign-in, found by its mark (a keyed hash of the
  cookie's random part, the one its nudges carry). Every signed-in request
  reads it with the person's row, in one read (`security.current_person`):
  an ended row is a sign-in signed out, and its cookie, any copy of it too,
  is nobody's. Signing out here ends this one's row (before this, a copy of
  the cookie stayed good until Sign out everywhere); signing one out from
  another ends its row and takes its nudges; Sign out everywhere deletes
  them all (the generation moves on as before); deleting an account deletes
  them in code. A sign-in from before the list is given its row on its next
  page, its day from the cookie's own signed time (a sign-in's cookie is
  signed once). A row is listed for 30 days from the day it signed in, as
  its cookie lasts, and swept two days after. The two writes a page can
  make (that row, and "last here" moved on to today, once a day) are its
  first, on a connection of their own, and only before the request's own
  session has begun (`signins._aside`).
- **Not for the Pad or Flip**: Settings on the site only.

Checks: `verify_socialauth.py` section 21 (the names from a browser's words;
one row at joining, its days in its own zone and its offset in the cookie,
the table's columns; the list on both devices and its words; one signed out
from another, its nudges with it; never another's, never without the token;
signing out here ends every copy; a sign-in from before the list, its day,
and staying out; last here moving on; 30 days listed, swept after; Sign out
everywhere; deleting an account with SQLite's cascade off), and section 14's
census of the site's tables and indexes.

## 145. Back to your Studio (Dec 20)

The owner, Dec 20, of their art post Kind Kitten: "How do I make it so
people can't see this post on home or bloobtoob", then "Move it back as a
draft". Mocked in the real pages (the ⋯ now and with the row, what it asks,
the Studio after; https://claude.ai/artifact/4DuUNDbGs1VKzYk1h4jzXf), and the
owner's "Yes" to its one question, A: its hearts and comments do not come
with it (DECISIONS.md, "Back to your Studio, built").

    /p/<id>/studio          POST (JSON, the page's token): your own post's
                            drawing a draft again, the post gone; {ok, go}
                            to the Studio

- **The row** (`_post.html`, `data-act="studio"`): "Back to your Studio",
  "Off Home and your page. A draft again, until you release it.", the last
  line of the first card of your own post's ⋯, wearing a draft's pen tip at
  a sheet's height (`_icons.html` `draft(fit=true)`). Where Post again is
  (the card's `data-again`, and now `data-studio`): a post of yours with a
  drawing of yours, never a draw-back (it holds somebody else's lines too),
  never words alone, never one taken down.
- **Asked once** (`#studioSheet`, Delete's own sheet): "Back to your
  Studio?", "Kind Kitten leaves Home, BloobToob and your page, and waits in
  your Studio as a draft until you release it. Its hearts, comments and
  reposts don’t come with it, and quotes of it will say it’s gone." (since the
  owner's "Yes, change the sheet's wording", Dec 20: what Delete takes, said
  whole; an art post by its title, set as text; any other "It"; the
  feed by the name the site gives it), Keep it here, and Move it back in an
  action's purple, not Delete's red: nothing drawn is lost.
- **Moved** (`posts.post_to_studio`): Skribl makes the draft
  (`skribl.draft_from_post`, docs/INTEGRATION.md: the drawing whole, its
  picture and music as data, its title, the editor that made it, its own
  small picture), then the post goes as Delete takes it (`drop_post`: its
  hearts, comments, reposts, bookmarks, pin, the drawing), in one
  transaction. Then the Studio, where it waits on the easel; Release puts it
  out again as a new post, the Studio's own Release, unchanged.
- **No room**: a Studio holding all it can (100 drafts) answers in the
  drafts' own words, "Your Studio is full. Release a piece, or delete one,
  to make room for this one.", said in the sheet, and the post stays.
- **Not for the Pad or Flip**: their Release is unchanged (A).

Checks: `verify_studio.py` section 22 (where the row is and is not; what it
asks, named and not; Keep it here; Move it back: the Studio, the draft whole
with its picture, the post and its heart gone; a Flip as a Flip; never
another's, a draw-back, words alone, or without the token; a full Studio),
each part shown red by breaking it; the ⋯'s words in `verify_socialposts`
and `verify_socialmute`.

## 146. Blooby at the top of blooby.app, and BloobToob at /bloobtoob (Dec 21)

The owner, over BloobToob's address ("I noticed the address still says
/flows not /bloobtoob") and Cal's plan for the whole house: "blooby.me is
someone else's.  One house at blooby.app with bloobtoob forwarding in for
now." `social/addresses.py`, `social/__init__.py` (`init_social`'s
`url_prefix`), `social/watch.py`, `app.py`:

    /                       Home itself (a redirect to /social/ until then)
    /@<handle>, /studio, /explore, /letters, /p/<id>, ...
                            every other page, the folder's name gone from
                            in front of it
    /bloobtoob              the full-screen feed (sections 69 and 141); /flows and
                            /watch land on it
    /home/more              Home's next page (/social/feed: at the top, /feed
                            is Skribl's own page)
    /social/static/, /social/sw.js, /social/manifest.webmanifest
                            stay: the site's own files
    /social/<anything else> goes on to the same page at the top

- **The Pad, Flip and a drawing's link are where they were** (/skribl-pad,
  /flip, /s/<id>), and so is every other address of Skribl's but the top,
  which was the Pad on any address but the site's own.
- **What stays in /social/, and why**: the top has Skribl's own of each; a
  device that takes nudges holds them under the worker's folder, so a worker
  that moved would have left every phone to be asked again; and an app on a
  Home Screen is known by the manifest's id, `/social/`, which is kept.
- **An old address lands** on the same page with what it was asked for; what
  a page left open sends goes on whole. 302 and 307, never kept by a browser:
  were the deploy before this one put back, whose top sends people to
  /social/, a browser that had learned the other way for good would go round
  and round between the two. It can be made permanent once this has lived a
  while.
- **The lock** (section 134): an old address is as open as the page it leads
  to, so the owner's bookmark of the sign-in page still gets in; every other
  is the splash, and says nothing of where it leads.
- **Nudges**: no page is in the worker's folder now, so turning on waits for
  the site's worker by name, and a tap asks the open windows which can go
  (section 19's push.js and push-sw.js); the Pad and Flip never answer, nor
  does a page with one of them open over it. A browser looks for a newer
  worker as a page in its folder opens, and none is there, so the first page
  opened in a day asks (a device turned on before the move would have kept
  the old one, and opened a window for every tap).
- **At the address the demo moved from** (`SKRIBL_SOCIAL_MOVED_HOSTS`), the top
  goes on to blooby.app as Skribl's did, but for somebody signed in there:
  their passkey is that address's, so Home stays theirs (it was at /social/
  there until now). With the lock on, everybody is sent on either way.
- **Skribl's own worker** (/sw.js, in the Home Screen app, for drawing with no
  signal) stood behind the whole address, which is every page of the site's
  now, each of which would have woken it for nothing. It stands behind the
  Pad, Flip and the Library alone (`skribl/routes.py` `worker_scopes`); the one
  already on a phone takes itself away the next time the browser looks for a
  newer one, and lets go of any copy of the top it kept while that was the
  Pad.
- **bloobtoob.com**, the owner's, forwards to blooby.app/bloobtoob where the
  name was bought; nothing here knows of it.

Checks: `verify_social` section 1 (the top, no address claimed twice, every
old one, never another site's), `verify_lock` (the old addresses under it, and
signing in from one), `verify_socialpush` section 8 (a tap with a window open,
with the Pad's alone, and turning on beside Skribl's worker), `verify_offline`
(Skribl's worker behind its own pages alone; the top is nobody's to keep), `verify_socialposts` section 21 (405 for what
is Skribl's), `verify_socialapp` (the manifest), `verify_brand` section 5
(BloobToob's address, the switch both ways). Every check was shown red by
breaking its part, and the whole was rehearsed over the version before it and
put back: DECISIONS.md, "Blooby at the top of blooby.app, and BloobToob at
/bloobtoob".

## 147. Nothing you are making is lost when its page goes (Dec 21)

Found by the cold read of that day's move to the top of the address: a drawing
being made in the Pad over a page (Make's Draw, a comment's, a letter's) went
with the page, by a reload, a link, or a nudge tapped on a phone, whose app has
one window. The owner, as it was being mended: "You are finding so many things,
maybe look harder?" So every place a person draws or writes on the site was
opened, half filled, and its page taken away.

- **A drawing under way is kept as it is drawn**, on the device, for this
  person, under what it is for (Skribl's `lib/composekeep.js`, asked for through
  `lib/composehost.js` `keep`; the site's `over.keep`, `social.js`). Each door
  has its own: Make's Draw and Flip; a comment on this page; a letter to one
  person, and one written back; a draw-back on one post; a saved draft opened in
  a post; a posted drawing being edited; a new face, and the one you have. Open
  that door again and the Pad comes up with it, Undo and timing whole, theirs
  under the pen where there was one. One door's is never shown at another, nor
  to somebody else signed in on the same browser, nor in the Pad's own page.
- **What the site's own pages hold is kept on one shelf** (`window.SocialKept`,
  `social.js`; IndexedDB `blooby-compose`, the store Make has used since section
  60): Make's post; a draw-back on each post, by itself; a comment's words and
  the finished drawing in its box; Edit post's words, until Cancel or Save; Edit
  profile's fields, until Cancel or Save, and never over a profile changed
  since. All for a fortnight.
- **Nothing is put away by something else.** A draw-back begun while Make holds
  something, and the other way round, each waits whole for its own door; so does
  what Make holds while a post, or a piece of art, is edited. A finished
  draw-back put away unposted is in its sheet when its pen is pressed again.
- **What is chosen and typed for a drawing goes with it**, over a page and on the
  editors' own pages: how it is wrapped (a paper drawn by hand and its tune
  whole), a title and a caption, the words in Text's box; and a wrapping paper
  still being drawn waits in its own layer, by its × or by a page that went,
  until it is used (`verify_keepsheet`). **The words first** (Dec 22): words
  typed in Text's box with nothing drawn yet are the first line of the drawing,
  and are kept as one is, where until then an empty canvas kept no draft.
- **It is let go of** once it is posted, sent, saved or taken out with Remove.
- **It comes up quietly**: the editor starts in the drawing's own shape with the
  empty canvas's words held back until it is in, so nothing flashes or jumps.
- **A shelf that is slow, or never answers** (an iPhone's has gone quiet for a
  page's whole life), holds no door shut: a second and a half, and then the door
  opens without it; what comes later goes in if nothing else is there, and words
  typed meanwhile stay, under it.
- **A phone that can keep nothing** (Dec 23: it is full, and every write is
  refused, to the store and to its note alike): what is typed is held by the
  page's own place in the tab's history, which needs no storage. It is there
  after a reload and after Back to that page, for as long as the tab lives;
  not once the app is closed. Only then: what the store or the note took is
  theirs alone, so nothing posted or let go elsewhere comes back out of a
  page's history. A profile's tabs take it along (`SocialKept.held`).
- **Posted, Make's box is empty before the page is left** (Dec 23): a browser
  keeps a field's words for Back, and a posted line stood in Make again on
  the page it was posted from.

Nothing new is on any screen, and nothing leaves the device. NOT KEPT, on
purpose: a report's words (somebody else may use the phone), a passkey's name, a
search. Signed out, Make keeps under the device's own key (`~out`) as it did.

`verify_keepdrawing` holds it (its docstring says each part); `verify_composer`
12 and `verify_socialletters` hold what was there before. How each row was shown
red: DECISIONS.md, "Kept while it is made".

## 148. Blooby's own files, lighter on phone data (Dec 21)

The owner, on a phone with no Wi-Fi: "It's so slow to respond.  Load times are
long", and then, with Running Blooby's "Pages answer in under 0.1 s": "I don't
have internet so it's data, but the response time seems good". The server was
quick; what it sent was heavy. The site's scripts and styles are written in
comments, as all of this is, and went out to phones with every word of them,
where Skribl's have had theirs taken out since v315.

- **Packed as Skribl's are** (`skribl.pack_static`, asked for in
  `social/__init__.py`): comments out, compressed once per version, done before
  the first visitor. Every site file together, 295 KB on the wire to 140;
  `social.css`, which every page waits for before it can paint, 90 to 29.
- **When it matters**: the first open after a new version. A file is named by
  its content and kept for a year, so a phone asks again only for what changed,
  and on a busy day that was most of it, several times.
- **Nothing on a screen changes**, the pages leave as they were, and the files
  on disk keep every word.

`verify_assetcache` (another blueprint's files, packed the same),
`verify_jsstrip` (every file of the site's still compiles, every sheet means the
same to a browser, rule for rule), `verify_hostconfig` (gunicorn has them ready
before its first visitor).

## 149. How fast your profile picture draws (Dec 21)

The owner: "Also add choose how fast your profile pic draws". Mocked with
lengths, a slider for the exact seconds, and As drawn; the owner: "Real time
could be a long time.  A few choices, but longest should be 4 or 5 seconds
right?", and to three of them, "Your picks!"
(https://claude.ai/artifact/PuQh9kLVQLcEDv39QCemkM).

- **Where**: Your face, under the face itself (`_face.html` `face_doors(who,
  pace=True)`): Draws in, 2 seconds, 3 seconds, 5 seconds, in the site's one
  pill, and a line that says what it does. Not before there is a face, and not
  among the first steps' doors.
- **A tap is the change** (`profile.js`), and the face above draws again at that
  pace, with the drawing it already has (`SkriblFace.again`: nothing is fetched).
  One that did not reach the account goes back and says why.
- **Kept with the person, not the drawing** (`social_people.face_secs`, migration
  `3e9b71c4d2a8`; `models.face_secs`), so a new face keeps it. Everybody starts
  at 3, kept as none. `POST /you/face-pace`, `{"secs": 2, 3 or 5}`.
- **Everyone who opens the profile sees it so**, a face drawn in a second and one
  drawn in an hour alike (the face player's `secs`; it was four times its pace,
  or within five seconds). Under Reduce Motion, and for a viewer who starts
  drawings with a tap, a face rests finished as it did.
- **Flip**: a face is drawn in the Pad. When moving faces come (FUTURE.md 6ay,
  36) this is asked of them.

`verify_facepace` holds it; `verify_socialprofile`'s face draws in three.

## 150. Pull to refresh, in the Home Screen app (Dec 23)

The owner: "You should be able to pull down to reload in case it gets stuck."
Mocked with a pill and its words; the owner: "I guess build it.  Other sites
just show the reloading when you pull down far enough.  Here it is on
Bluesky" (https://claude.ai/artifact/GoDyCBHyzNfFHoBHnrqbwu). So: no pill, no
words.

- **Where**: every page of the site, opened from the Home Screen. A browser's
  tab keeps the browser's own pull and never fetches the script; a desk has
  its reload. Not on the full-screen feed nor the first steps.
- **What it does**: a finger drawn down from the top of the page opens a gap
  under the top bar, half the finger's travel, and the page under it comes
  down; the top bar and the bar along the bottom stay. In the gap a ring in
  the pen's purple draws itself as the finger goes. At 64px it is as far
  round as it goes, three quarters, an open ring so that its turning shows:
  let go and it turns, the gap rests at 64, and the page reloads. Let go sooner,
  or push back up, and the gap glides shut and nothing happened. The gap
  stops at 96.
- **As it catches** (Dec 24; the owner's "A and yes" to the mock "When the
  pull catches"): at 64px the ring gives one tiny hop, up 5px, a hair below
  and home in 380 ms, which is the Pad pen's own hop when it is ready; and a
  phone that lets a page tick (Android's Chrome and Samsung's browser, once
  the page has had one tap; no iPhone) gives one short tick, 15 ms. Once a
  catch: again only when the pull is eased back 12px or more under it and
  brought down again. No hop under Reduce Motion, and the tick still.
  Neither with no signal: that pull will not reload, so it has not caught.
  The hop is the script's, as the turning is; the stylesheet has no part.
- **Where one begins**: on the top bar or anywhere on the page, the bare
  ground under a short page's last thing too (Search, an empty Studio,
  Letters end well above the bar; since Dec 24). Never on the bar along the
  bottom, a sheet or a toast.
- **What never starts one**: a page not at its top, a finger that goes
  sideways first, a second finger, a field with the keyboard up, a sheet
  open, a drawing full screen, anything under the finger with a gesture of
  its own, the splash.
- **A page that cannot come back is not left for** (the app has no reload
  button: a reload that fails leaves the phone's own error page). Before it
  reloads, the pull asks the site whether it is there (a `HEAD` of the
  host's health check, `/healthz`, named on the mark by `pull_ask()`), the
  ring turning meanwhile. With no signal (nothing is asked, and the ring
  never catches), the site not reached, an answer that it is not ready, or
  five seconds with no answer, nothing reloads: the gap glides shut and the
  toast says the site's own sentence for it (`site_words.network`).
- **Nothing is lost by it**: what was being typed is kept as it always is
  (section 147).
- **Reduce Motion**: nothing moves. The ring fades in under the top bar, on
  a round of the page's ground with the card's line round it, and never
  turns or hops.
- **How**: one mark, the first thing in the page's column (`base.html`
  `.pull-gap`), Skribl's `lib/pullrefresh.js` through its seam
  (docs/INTEGRATION.md, "A pull to refresh for your Home Screen app"), asked
  for by `social.js` in the app alone, and `social.css` THE PULL TO REFRESH.
  At its top the app's frame does not stretch by itself (`html.pull-top`);
  away from it the frame is as it was.
- **The Pad and Flip** have the same pull from their top bar, where the whole
  page comes down as one piece (DECISIONS.md, "Pull to refresh, built"). A
  pull that starts on the paper is a line.
- **Not seen on an iPhone**: this box has none. docs/DEVICE-CHECKLIST.md has
  its taps.

`verify_pull` holds it, the site's pages and the editors'.

## 151. The flourish is the tongue (Dec 23)

The owner, of the flourish under "draw themselves", traced from their own
picture on Nov 29: "Change the flourish.  It exists several places.  It
looks fake/inauthentic". Then, of brush underlines: "I like it kinda looking
like a tongue". And of the mock's three
(https://claude.ai/artifact/9cJwkUwAvv8itrzdj1TMgr): "A".

- **Where**: its two places, as before. Under the last two words of the
  front page's headline (`home.html`, `.hand`), and under the chosen tab of
  a profile (`_profile.html`, `.prof-pen`). There are no others.
- **What it is**: a brush stroke, thin where it starts and fattening to a
  full round tip. Under the headline 3.2px to 8.0, the two words' width and
  a little past (106.4% of them), in the 36px of room the old one had, so
  nothing under it moves. Under a tab a short plain one, 1.1px to 2.6, in the
  old one's 50 by 14.
- **It is a real stroke**: each was drawn once through the real Pad with a
  pen's input and kept as the Pad recorded it
  (`harness/tools/flourish_pad.json`: every point's place, time and width).
  `harness/tools/make_flourish.py` makes `_flourish.html` from the recording
  and from nothing else: the shape is the outline of the Pad's own ink. A
  new stroke, the owner's own hand's for one, goes in the same way
  (`--draw`, or a recording put in the file) and the page follows.
- **It draws itself at the pen's own pace**: under the headline in one
  second, on a curve fitted to the recording's speed; under a tab in 0.3s,
  since that one is drawn on every tap. A pen line along the stroke's middle
  uncovers the shape through its clip (`social.css` FLOURISH), as before.
  Reduce Motion: there whole.
- **The same purple**, so the same contrast (4.0 to 1 in light, 5.5 to 1 in
  dark; a mark, not words). No shadow.
- **Not touched**: the ring the page you are on stands in, and Make's nib
  line; nothing of the Pad's or Flip's.
- **Still the owner's, whenever**: a stroke of their own hand in its place.

`verify_social` (its part 4) holds the headline's: as wide as its words, a
tongue off the paint, its shape the Pad's own ink, and the page made by the
tool as it stands. `verify_socialprofile` (its part 15) holds the tab's.

## 152. The phone's own stopwatch, on Running Blooby (Dec 23)

The owner's brief for the three days (docs/THREE-DAYS.md, day one, 2): "The
server is quick already (Running Blooby: pages answer in under a tenth of a
second). So put the phone's own stopwatch beside it there (tap to painted, by
page, totals only; that one is a yes already, show me its picture when it is
in) and chase what the phone shows." Behind it, Dec 20: "It takes around 1
second no matter what button."

- **What is counted**: a tap on a link of the site's, on a screen a finger
  works, that opens another of the site's pages. The page it leaves keeps
  when the tap was (the tab's own storage). The page it opens reads the
  browser's own record once it has been shown and the phone is idle, and
  sends three numbers: from the tap until the page was asked for, from the
  asking until its first byte, from the asking until it was painted. And the
  KIND of page it is (`base.html`'s own word: Home, a post), never which.
  Once a page (`social.js`, THE PHONE'S OWN STOPWATCH).
- **What is not**: a page reloaded, come back to, or opened by its address;
  the app's own launch; a page not in sight the whole while; a desk; a
  browser that does not say when it painted. Nothing shows and nothing waits
  on it.
- **Where it goes**: `POST /pace` (`social/running.py`), which takes it as
  the site takes any change (this browser's token, from the site's own
  page), bounds it, and keeps it in the server's own memory for an hour with
  nothing of who or where: no table, and six hundred a minute at the most.
- **The Pad and Flip, opened over a page** (Dec 24): Make's Draw and Flip,
  a comment's pen, a draw-back, a draft's tile. No page is opened, so the
  page that is left counts the tap itself (`social.js`, the overlay,
  `padOver`): from the tap until the editor says it is ready, as the kind
  `pad` or `flip`, with the two moments between read off the frame's own
  record of its open (it is the site's own address): when it was asked for,
  and when its first byte came. So for an editor "shown" is READY, the
  moment a line can be drawn, not the first paint, which comes seconds
  sooner and is no use to a hand. A new editor alone: one already in the
  frame comes up at once, and that is no wait. Not counted if the page was
  out of sight at any moment of the wait, nor on a desk. Skribl is asked
  nothing new for it: `lib/composehost.js` already says ready.
- **What Running Blooby says**, in Health, under the server's own pace: "On
  a phone, a tap shows its page in about 0.9 s", then the kinds tapped most
  (four at the most, AND THE SLOWEST KIND ALWAYS AMONG THEM, the last of
  the four where it would not have been: the row is there to be chased, and
  the Pad is tapped less than Home) with each one's middle, the slowest,
  and how many taps;
  and a row under it, "Where that time goes": before the page is asked for
  (the page gliding away), until it starts to arrive (the trip, and the
  server), and the phone drawing it. Before any tap: "No taps timed in the
  last hour".
- **Privacy says so**, under "What we don't do", in one sentence.
- **Not yet**: the Pad and Flip ON THEIR OWN PAGE (the Studio's Draw and
  Keep drawing, the Home Screen's own Pad). That page is the engine's, with
  no script of the site's on it, so its count needs a seam: Skribl leaving
  a plain note of its own open (when it was asked for, its first byte, when
  it was ready) for the site's next page to pair with the tap it kept.

`verify_socialsafety` (its part 0, run first) holds it: the counting and the
four kinds named, the page's rows empty and full, a real tap counted once by
its kind, the Pad and Flip over a page each counted once by theirs and not
again when opened again, what is not counted, the address's guards, and
Privacy's sentence.

## 153. Saved means saved in the Studio (Dec 24)

Walked first-hand on the morning of Dec 24 (the page "Blooby, walked", A):
the Studio, Draw, a line, Done. The Pad said "Saved. Play to watch it, or
Keep drawing to add more", and the Studio, gone back to, was empty: the word
was true of the phone alone (the editor's own autosave), and the Studio had
a piece only once the menu's Save was pressed. The owner's yes ("I like all
your ideas") to the pick: a piece drawn from the Studio saves itself into
the Studio, at the moment it says Saved.

- **Where:** the Pad's own page, for somebody signed in with a Studio
  (Skribl's `set_studio` seam, which the site answers; `SKRIBL_DRAFTS.studio`
  on the page). Never a composer: a post's drawing is its post's.
- **When:** as Done says "Saved" (`app.js` `endRecordingTake` asks
  `lib/savedrafts.js` `keepSelf`). The drawing goes into the person's drafts,
  which are the Studio's work in progress: made the first time, written over
  after. Nothing more is said when it lands, and no name is asked for; the
  menu's Save still asks one the first time, and until then the piece goes
  by its date name ("Drawing · Dec 24 9:05 AM").
- **One piece, never a copy.** A page forgets which draft its canvas is each
  time it loads, and the menu's Save after a reload made a second draft of
  the same drawing. `keepSelf` (and the menu's Save, here) looks once a page
  at the draft this browser noted its canvas was (with the moment the server
  wrote it), and takes it up again only if the canvas begins as that draft
  does (its first sitting's moment, else its first twelve points): the same
  piece, further along. It
  is written over only from the copy this browser last wrote; changed on
  another device since, both are kept, as Save keeps both. Anything else on
  the canvas is a new piece, so a note gone stale never writes over another
  drawing.
- **Opened again from the Studio while further along on this canvas** (left
  in the middle of a take): the canvas stays and the Studio's piece is
  brought up to it. It was asked about as another drawing ("Open ...? What's
  on your canvas now goes to Drafts first"), and Open it filed the newer one
  as a second piece of the same name.
- **When it cannot reach the Studio** the drawing is where it always was, on
  the device, and the toast says so in place of "Saved": with no signal,
  "Kept on this device. Your Studio gets it when you’re back online.", and it
  goes by itself when the signal is back, at the next Done, or the next time
  the Pad opens; a full Studio, "Kept on this device. Your Studio is full.
  Release a piece, or delete one, to make room for this one."
- **The way back waits** (two seconds at most) for a piece still on its way,
  so Done and then the arrow at once goes back to a Studio that has it.
- **The arrow keeps the piece too, in the Pad and in Flip** (the owner's
  pick, Dec 24: "Three small looks is yes to all", its fifth). Flip has no
  Done, so the arrow is how a Flip reaches the Studio without the menu's
  Save; a Pad left with a take still open is kept as well. Kept as Done
  keeps it: one piece, quiet, nothing sent while it is drawn; with nothing
  new since the last keep nothing is written and the arrow goes at once.
  Nothing is said on the way out (a note risen as the page goes is a flicker
  nobody reads): a piece the Studio could not take, or one still on its way
  when the two seconds are up, is owed, and goes by itself the next time the
  page opens or the signal is back.
- **Never a posted drawing opened again** (Wrap it again, the Library's
  Edit): that is the post's. Neither Done nor the arrow files a copy of it
  in the Studio.

`verify_studio.py` 23 and 25 walk each of these, every row shown red.

NEVER WITHOUT WHAT HAS NOT COME BACK (Dec 26). The piece is kept from what is
on the canvas, and a phone's store can be late with its photo: opened and left
by the arrow, the Studio's copy was written over without it. While anything of
the piece is still to come its copy in the Studio is left as it is, whole, and
is owed the piece; Done says so ("Kept on this device. Your Studio gets it when
its photo or song is back."); the menu's Save keeps both; and Release does not
let the piece go. `verify_studio2.py` (23 to 26 since that day).

WHAT WAS PROMISED REACHES THE STUDIO, WHATEVER THE CANVAS HOLDS BY THEN (Dec
26). "Your Studio gets it when you're back online" was true only of what was
still on the canvas: New in between, and the first was nowhere. It is kept whole
for the Studio as Done says so (`lib/tostudio.js`), and goes by itself when the
signal is back, or the next time either editor opens; into its own piece, once;
to its own person's Studio alone. AND A SAVE TELLS THE PIECE IT WAS MADE OF: New
pressed while the first was still on its way, and the second drawing was written
over it. A full Studio says so the next time either editor opens ("A drawing is
waiting on this device." and the Studio's own words), and it goes once there is
room. What it leaves: the Studio's own page does not send; the Pad or Flip does.
`verify_tostudio.py`, `verify_tostudio2.py` (27).

## 154. It is you, asked once more (Dec 24)

The security pass of Dec 24 (the page "Blooby, walked", S1; the owner's yes,
"I like all your ideas"): a sign-in lasts thirty days, and on a phone left
unlocked anybody holding it could open Settings, add a passkey of their own,
and keep the account for good. Removing a passkey and deleting the account
stood open the same way, and so did an admin's sign-in link for somebody,
which adds a passkey by another door.

- **The rule** (`social/passkeys.py` `proved`): each of those four doors asks
  that this browser showed one of the person's own passkeys (Face ID, a
  fingerprint, the device's code) within five minutes. A sign-in counts for
  its first five (the cookie is signed once, as a passkey signs it in). After
  that the passkey is shown once more (`/you/prove/options`,
  `/you/prove/verify`: a sign-in's ceremony, for the signed-in person's own
  passkeys alone), and a note of it is kept for five minutes as a row of the
  ceremonies' own table (`social_challenges`, purpose `proved`), for this
  browser's session and this person. Nothing new is kept and no cookie is
  added. Somebody else's passkey proves nothing; another browser of the same
  person is asked for itself.
- **The doors:** Add a passkey (`/you/passkeys/options` and `/verify`: 403
  `{"error": "prove"}`), a passkey's Remove (back to Settings with its
  note; another's key and the last one answer as they did), Delete my
  account (after the handle is typed right: the page again, saying why), and
  an admin's Help someone back in and Make a sign-in link (the Invites page
  again, saying why). The CLI's `social recover` is a shell on the server
  and is not asked.
- **In the page** (`passkey.js`): a form that needs it says `data-prove`; its
  press shows the passkey first, then the form goes as it always did. Add a
  passkey shows the person's own first, then makes the new one. One sentence
  for a door that asked and was not shown it, in Settings' note, under the
  form, and on the two pages: "That needs your passkey first, so we know
  it’s you. Nothing changed." A prompt put away says the ceremonies' own "No
  passkey was picked. Try again when you’re ready."
- **Not tested here:** an iPhone and Windows Hello. Add a passkey is two
  prompts from one tap where the first is needed; a browser that will not
  put up the second says "No passkey was picked", and the next tap goes
  straight to the new one (the showing lasts five minutes). On the owner's
  device list (docs/DEVICE-CHECKLIST.md).

`verify_socialauth.py` 22 walks each door, each row shown red; a suite's step
that posts one of these forms with a bare client shows the passkey first
(`harness/proving.py`).

## 155. Blooby's own no-signal page (Dec 24)

Walked on Dec 24 (the page "Blooby, walked", D; the owner's yes): with no
signal, a tap on a page of Blooby's (Home, the Gallery, a post) landed on the
phone's own grey error page, and the Home Screen app opened with no signal was
the same. The Pad, Flip and the Library already open with none (Skribl's own
worker, behind those three pages).

- **What it is** (`social/nosignal.py`): a service worker behind the site's
  pages (its script at `/no-signal.js`, standing behind `/`) that does one
  thing. A page asked for with GET is always asked of the network, with no
  timeout and nothing kept; only when the network cannot be reached at all is
  the answer the one page the worker carries. A file, the API, a form's post
  and a drawing are not touched. The Pad's, Flip's and the Library's pages
  keep Skribl's own worker, which is nearer.
- **The page** (`nosignal.html`): the kind cards' look, whole in itself
  (its styles and Blooby asleep are inside the worker's script, nothing is
  fetched, no script runs): "No signal", "What you made is safe. Try again
  when you’re back.", and Try again, a link to the same address. Light or
  dark as the phone is.
- **Only in the Home Screen app**, as Skribl's worker is (`lib/offline.js`
  says why): a tab has the browser's own page and its own way to try again.
  Asked for by the page of somebody signed in (`base.html`'s meta,
  `social.js`).
- **Only where the site is at the top of its address** (blooby.app): in a
  folder of its own, that folder's worker is the nudges', one to a scope.
- **Off with one setting:** `BLOOBY_NO_SIGNAL=0`. No page asks for it, and
  the script served takes the worker away from every device that has it, at
  that device's next page with a signal.
- **Open while the site is locked** (`lock.py` OPEN): the script holds one
  page of words and a picture of Blooby, nothing of anybody's.
- **Rehearsed** (`harness/tools/rehearse.py`, open and locked): the version
  before running, this one in its place, the version before put back (the
  worker stays on the device, its script nobody's there, and every page still
  opens through it), this one again.
- **Not tested here:** an iPhone. On the owner's list
  (docs/DEVICE-CHECKLIST.md).

- **The page's own request, handed on as it is, and nothing cleverer.** A
  worker left idle is put to sleep, and a tap then waits for it to wake:
  about 15 ms on a phone's page with the processor slowed four times
  (Chromium; 0 to 4 awake), not measured on an iPhone. Browsers have a way
  round that wait (navigation preload), and it is not used: in a Home Screen
  app on an iPhone it has answered with an empty page, a blank white screen
  (WebKit's bug 236483; whether it was mended could not be read from here).
  The phone's own stopwatch (Running Blooby) says what a tap costs on a real
  phone; if it is too much, the switch above.
- **A page of its own, never one inside a frame** (an editor over Make):
  what happened to that is the site's own page's to say (section 156).

`verify_socialapp2.py` (verify_socialapp.py's section 21) holds it, each row
shown red; `verify_lock.py` 3 its open script.

## 156. An editor that does not come is put away (Dec 24)

Walked on Dec 24, Make with no signal: a tap on Draw left "Opening the Pad…"
over the whole screen with nothing to press. In the Home Screen app, which
has no Back, the one way out was to close the app. The overlay had no way out
of its own: the editor's × is the way, and it was the editor that had not
come. So for every editor the site opens over a page (Make's Pad, Flip and
letter, a comment's Pad and Flip, the face's Pad), in `social.js` `padOver`:

- **The frame has loaded and no editor is in it** (the browser's own error
  page, a page saying there is no signal, a page of the site's saying it is
  busy): the overlay is put away as a tap beside it would, and the person is
  told why in the site's one sentence for a thing that did not reach it
  ("That didn’t reach us. Check your connection and try again.",
  `site_words.network`, the pull's too). WHERE IT CAN BE SEEN: Make and the
  reply box say it in their own line (`onLost`; each is a sheet on a phone,
  and stands over the toast); a letter's and the face's overlays, opened
  from a page, say it with the toast; and so does Make where its sheet went
  with the editor (How it works' "How the Pad works", a draft's tile: the
  two open together, and with nothing brought the sheet goes too). The
  person is back where they were, what they typed as it was. The frame is
  emptied, so the next tap asks for the editor afresh.
- **A drawing opened to be changed is still there:** only the frame is
  emptied. What the host and the editor each keep of a drawing is not
  touched, so it stays on the post or the reply and is on the canvas the
  next time the editor comes.
- **The wait goes on:** nothing has come after six seconds (a signal too
  weak to load or to fail; a browser that says nothing of a frame that
  failed), or an editor's page has come and has not said ready after twelve
  (its page arrived and one of its files did not; a slow phone's Pad is
  still opening at six). Back, under "Opening the Pad…", above the frame. It
  puts the overlay away and says nothing: the person chose. Every fresh open
  is watched, the first on a page and each one after, and by either door:
  Make's Draw (`moved`), and a draw-back or a draft opened on its canvas
  (`underlay`, `openDraft`, watched as the overlay comes up).
- An editor's page says it is one as it is read (`window.SKRIBL_COMPOSE`,
  both editors); a page still on its way is waited for.
- **Not tested here:** an iPhone, where what a frame that failed says to its
  page is WebKit's to decide; Back after six seconds does not depend on it.

`verify_socialapp2.py` (verify_socialapp.py's section 22) holds it, each row
shown red.

## 157. What did not go is said where the person is looking (Dec 24)

Walked on Dec 24: a heart tapped halfway down Home with no signal sprang back
and nothing was said. The words were there, in the page's own line (`.say`,
`role="status"`), which sits at the feet of the feed: 5,000px below the heart
on the practice site. The same line takes a like's, a post's, a follow's and
a tab's words on every page that has one.

- **`window.SocialSay(line, text, near)`** (`social.js`): with the page's
  line in view, the line says the words, as it always did. Out of view, the
  site's toast says them and the line stays empty, so they are said once, to
  the eye and to a screen reader alike. In view is asked of the paint (what
  is painted at the line's first and last rows is the line itself), so a
  line whose box is on the screen and under the phone's bar is not in view. `near` is a
  selector for what was pressed (every heart), which the toast keeps clear
  of as it does of the menus.
- **Who says through it:** `likes.js` (a like that did not go), `posts.js`
  (whatever it says to the page's line), `follows.js` (Home's pill that
  could not bring the other posts), `tabs.js` (a tab that could not).
- **No new words:** each says what it said before ("That didn’t reach us.
  Check your connection and try again.", "This page went stale. Reload it,
  then try again."), where it can be seen.

`verify_socialapp2.py` (verify_socialapp.py's section 23) holds it, each row
shown red.

## 158. Make with a drawing attached: fit, and the fade (Dec 24)

The owner's yes ("Three small looks is yes to all", Dec 24, its third) to the
page's "Make, after a draw-back: the last choice cut in half". Under a
draw-back's drawing Make has four quiet rows (who can draw back, what it
shows, its wrapping paper), and on the owner's phone the fourth was sliced
through its words, 23 of its 44px showing.

- **Fit.** While a drawing is attached, the box typed in starts two lines
  tall (54px) where it is three and a half (92px) without one. It has one
  row of its own there and the sheet's floor for it (`compose.js` `shown()`,
  `social.css` `.cmp.has-drawing .cmp-words`), so it still grows with what is
  typed. On a phone 402 by 874, on a drawing made on a phone (378 by 428, the
  shape a draw-back takes from what it answers), the four rows are whole,
  17px under the fourth.
- **Fade.** Where the sheet's own scroll still holds something under its
  foot, its last 34px fade into the sheet, by as much as is left to see:
  whole with 34px or more below, less over the last of the way down, clear
  at the end (`compose.js` `more()` sets `is-more` and `--cmp-more`, 0 to 1,
  on `.cmp-scroll`; `social.css` masks it). The mock's fade was all or
  nothing, and built so it would have popped as the end was reached. It is
  the content's own going, never a shadow laid over it, and the one soft
  edge on the sheet. On a shorter phone (375 by 667) and on a computer the
  rows are under the foot either way, and only the edge says they are there.
- It is read again whenever the scroll or anything in it changes size (one
  ResizeObserver on the scroll and its children): a drawing attached or
  taken off, the rows, a line typed, the keyboard, the screen turned.
- **Not tested here:** an iPhone. The mask asks for a sum inside a colour
  (`rgb(0 0 0 / calc(...))`); a browser that will not take one falls back to
  the whole fade, the pair of lines before it.

`verify_composer.py` (section 14) holds it, each row shown red.

## 159. A post's own page on a phone: the drawing whole, and the answers line on the foot (Dec 24)

The owner's "All yes" (Dec 24, about 8:50 PM) to the page "Your own post,
after a friend draws back", its C and the four lines with it. It was the
fourth of "Three small looks" ("Your own post: I mock my two ideas, unless
you tell me yours"), and the moment the three days' brief ends on: the first
artist comes back and sees what the friend saw.

**What was wrong.** On a phone, a drawing made on a phone took seven tenths
of the screen's height (the player's own ceiling) and ran under the answer
bar, its Watch again with it; and the draw-backs on it were a screen down,
under the player's line, the row and the date. Nothing on the first screen
of her own post said a friend had answered. Home and Activity said it well.
A desk already had the draw-backs beside the drawing.

**What Nov 29 decided, and what stays of it.** Home's answers line was left
off a post's own page on purpose: "its strip says it" (section 73). That
holds wherever the strip is in sight. So the line here is ONLY THERE WHILE
THE STRIP IS NOT, and nothing is said twice.

- **The drawing takes the room there is** (`social/static/postfit.js`). From
  where it stands to the top of what stands on the screen's foot (the bar,
  the answer bar, and the answers line where there is one), less 18px (8 until
  Jan 2: its own line goes along there as it plays, 182), said
  as the page's own ceiling for a drawing (`--page-tall`, on the page), which
  the page's drawing now reads on a phone as it does on a desk, and the
  drawn comments under it with it. MEASURED, since where the drawing stands
  depends on words that wrap; and BEFORE THE PAGE IS FIRST SHOWN
  (`blocking="render"` on a deferred script in the head: Chromium from 105,
  Safari from 18.2; elsewhere a deferred script like the rest), so it is
  never seen at two sizes. Again when the screen's WIDTH changes, never for
  its height alone (a phone's own bars and its keyboard change that, and a
  drawing that followed them would jump). NEVER BY MORE THAN THREE TENTHS: a
  drawing that fits is not touched, and one with less room than seven tenths
  of its height stands at seven tenths, its foot under the foot of the
  screen by what is left. So its size goes one way as the words grow. (As
  first built it was left as it was there, and a caption one line longer
  made the drawing bigger, and cut: seen in the app's own frame the night it
  was built, and changed.) A SCREEN WIDER THAN IT IS TALL IS LEFT AS IT WAS:
  nothing of a drawing fits over the foot of a phone on its side, and a
  phone is turned to see a drawing bigger.
- **A tall drawing nobody has answered stands whole too**: the same rule,
  with no line to keep room for.
- **The line is Home's own** (`_post.html` `answers_line(c, foot=true)`): the
  newest three answers as tiles of what each added, and who ("Juno drew
  back"; "Theo, Mira and Juno drew back"; "Juno, Mira and 46 others drew
  back"), what a screen reader hears, by the count's own rules. It stands on
  the answer bar (on the bar where a page has none), on their glass, from
  edge to edge, 44px to a finger; while it shows, the answer bar's own
  hairline steps back, so the foot is one surface with one edge. No shadow.
- **Only while the draw-backs are out of sight** (`posts.js`): on while their
  own label ("1 draw-back") is still under where the line stands, off the
  moment the label would come up over it, on again scrolled back, and away
  for good once scrolled past them. A fade of 0.2s either way; put there and
  taken away under Reduce Motion. Asked of where the label is each time the
  page moves (the page's own scroller, `SocialScroll`: in the Home Screen app
  the page's frame scrolls, never the window).
- **A tap glides down to them**: the draw-backs' label 96px under the
  screen's top, and the label takes a keyboard's place. Put there under
  Reduce Motion.
- **Everybody who looks sees it**, signed out too, as on Home.
- **Her say**: once an eye on the page has hidden a draw-back or brought one
  back, the line would name what is no longer so; it stays away until the
  page is opened again.
- **The toast and what a keyboard reaches keep clear of it**, as of the bars
  (`--pk-room`; the scroller's room, the page's and the app's frame's).
- **A desk is as it was**: no line (it is not laid out at all), the drawing
  the desk's own size.

**On the owner's phone**, as Chromium lays it out with the Home Screen app's
frame, the iPhone 17's screen less its status bar (402 by 812) and the home
bar's 34px: a drawing made on a phone, under one line of words, was 320 by
568 with its last 75px and the whole of Watch again under the answer bar; it
is 248 by 441 with the line under it, and 273 by 485 where nobody has
answered. Under words of two lines, 232 by 413; of three or more, 224 by 398
(seven tenths), its last 5px under the line at three, 33px at four, where
Watch again is half under it. The page the owner said yes to showed a screen
with no status bar and no home bar (402 by 874: 302 by 537, "12% smaller",
where the phone's own is 22%); the true pictures were sent the same night,
and this waited for the owner's word on them.

**Not tested here:** an iPhone. WebKit's first sight of it is main's
iPhone-engine walk after the merge (`harness/webkit_smoke.py` reads the line
and the fit on the story's own post). The owner's list has the rest
(docs/DEVICE-CHECKLIST.md, "Your own post, after a friend draws back").

`verify_socialdrawback2.py` (verify_socialdrawback.py's section 27) holds
it, each row shown red.

## 160. A button tells you what it did (Dec 25)

The owner, about 6:05 PM on Dec 25, with a picture of their own post's ⋯ on
their phone: "When you click copy link or copy drawing link it should say
copied somewhere. If you click a button it should tell you its outcome unless
it's a link."

**It said so where nobody could see it.** "Link copied." was the menu's own
last line, under Delete: on the owner's phone that menu is about 450px longer
than the screen, and the line stood 355 to 393px below the glass. The same
line held what did not go: Edit post with no signal, and the three "Who can…"
pills springing back.

**Now:**
- **A link copied says so in its own row** (the owner's pick, B, over the
  toast Bookmark uses, from pictures at their phone's size, about 7:27 PM):
  "Copy link", or "Copy drawing link", becomes "Copied" in the small violet
  ink, its icon with it, and the menu stays where it is. Two seconds on it is
  itself again, as Settings' Copy link always was. Share…, where the browser
  has no share sheet, says "Link copied". One says it at a time, the one on
  the clipboard. A post's menu, a comment's and a released piece's, with one
  helper for the whole site (`social.js` `SocialCopied`); a screen reader is
  told which ("Drawing link copied.").
- **What did not go** is still said in the sheet's own line, and the line is
  in view wherever the sheet is scrolled: it keeps the place it has at the
  end, on the sheet's own paper, with nothing showing under it. Every sheet
  of the site's has it (`.post-sheet .make-sheet > .say`). So is the link
  itself, where a browser won't copy it.
- **The Studio's player** stands over the page on a phone, and the toast rose
  under it. Its Copy link says "Copied" on the button, which keeps its width;
  and what its ⋯ does ("Hidden from the Gallery", with Undo; "Saved as a
  file."; "Renamed.") is said over the player, clear of its buttons, with no
  closed eye beside words that are not about hiding.
- **A letter's ⋯** said "Sending…" while it deleted or took back. It says
  "Deleting…" and "Taking it back…".
- **A desk's toast** is as wide as its words, which stood nearer its right
  edge (14px and 6px of room). They stand in its middle.

**Every button was pressed to find these**, on a practice Blooby in the
owner's phone's own frame, with the signal there and with it gone; and
`verify_outcomes.py` presses them again each time: every one in every ⋯, one
of each kind on the pages. A menu that only goes away counts as silence.

## 161. A drawing's own words, its Bloob, in its post (Dec 27)

The owner's idea (Dec 19 and 26, FUTURE.md 6az), their "Yes to all" to it drawn
and their order, "Flip next, then posts" (Dec 27). What a person writes on the
back of a drawing in the Pad or Flip can go in its post.

- **Make's Pad and Flip have the paper's two sides** (`_compose.html`
  `data-bloob`, Skribl's `lib/composehost.js` `bloob`), a saved draft opened
  there too. Never a draw-back, a comment, a letter or a face: those are made
  for something that holds no words, and each has its one tab as before.
- **The Post sheet asks who they are for**, under the title: "Goes with it",
  chosen, "Anyone who can see the drawing can read it."; or "Just for me",
  "Only you can read it. Nobody else is told it's there." Its picture has its
  maker's name in its corner (163), so the words are read over as they will be.
- **"Just for me" is never sent to anybody else** (Skribl's
  `skribl/bloobs.py`), and is kept with the piece on every device of theirs.
- **Nothing is let go of here until the answer says the post has them**
  (`compose.js` has; `posts.py` post_new, post_edit answer `bloob`): the
  drawing kept on the device, and the Studio's draft of one that is released.
- **Edit post** opens the drawing with its words on their side, as they looked
  and for whom they were; changed, taken out or left alone, so is the post's.
- **Whoever answers a report** reads the ones everybody could: "On the back of
  it:", on the Reports page (`reports.py` _bloob).
- **They are read where the drawing is watched**, by whoever may (`_post.html`
  player, Skribl's `skribl_inline(bloob=...)`): on Home, on a post's own page,
  in BloobToob and in full screen, for a post that has some and no other. Its
  maker's name turns it (163; for its first two days, two tabs on the paper's
  edge). In BloobToob the side that is up is the one a tap, Space and the next
  slide are about (`watch.js` playerOf).
- **A small picture says nothing of them** (the owner, Dec 27: "the tab looks
  cheap on the gallery page"): the Gallery, a profile's tiles and the Studio
  are as they were.

THE SWITCH. On. `SKRIBL_SOCIAL_BLOOBS=0` in the site's settings (`compose.py`
takes_bloobs) puts it away with no deploy: the editors are as they were and the
Pad's own sheet says that the words stay; what posts have already is read as
before. Nor are they offered where Skribl is not told who the site's people are
(SKRIBL_CSRF_PROTECT off): words just for their maker could be read by nobody.
(`harness/verify_bloobpost.py`, `harness/verify_bloobread.py`; what a phone does
with them, `cal/lab-iphone-engine` harness/lab/iphone; the deploy,
`harness/tools/rehearse.py`.)

## 162. Search finds what a Bloob says (Dec 28)

FUTURE.md 6az, step 5, of the owner's idea of Dec 19 and 26: a drawing's own
words, on the back of its paper.

    /search?q=<words>&who=bloobs    See all of them: a row each, newest first,
                                    a page of twenty
    /search/more?q=<words>&who=bloobs[&before=<cursor>]
                                    its next page, as their rows
    /p/<post>?bloob=12-16           a post, opened on its words, those letters
                                    of them lit (a drawing outside a post too)

**On Search** (`gallery.found_bloobs`, `bloob_rows`; `_people.html`
`bloobs_box`): after People and Posts and right over the drawings, "Bloobs" in
their own heading, two rows, and See all when there are more. A row is one
link, 76px: the drawing whole and small on its own ground, 72px across, as its
tile shows it; the line that was found, 17px, two lines of it at most, with
the words of the search lit; and under it, 15px, the drawing's title and whose
it is. A small picture says nothing of its words anywhere else, as before.

**One that is just for its maker is found by its maker alone**, and its row
says "Just for you", with a lock. To anybody else every address that searches
answers for those words as it does for words nobody ever wrote.

**What is found**: what the words SAY, and nothing else; a name finds its
person and what they drew. Every rule Search has for a drawing holds: nothing
taken down, nothing its maker hid from the Gallery, nobody a block hides
either way, nobody the viewer muted. As somebody remembers them: any case, and
without the commas, the line ends or the apostrophes.

**WHATEVER THE ACCENTS** (Dec 29, the owner's "All yes": "let Search ignore
accents"), here and in the rest of Search and the Gallery's box: a post's
words, a piece's title, a name, a @handle. Cafe finds Café and café finds
Cafe, in any language that has them; people were found so already
(`people.fold`). One pattern does it everywhere (Skribl's `any_accent`,
`gallery._holds`), and the database's own language is asked nothing, so a
capital É is an é wherever the site is kept. A letter that is another one in
its own language (ø, ł, ß) stays itself.

**They are drawings**, so where no other is found nothing heads an empty
"Drawings" or says there are none. One found by its title and by its words is
in both. The Gallery's box is as it was: a wall of pictures, found by name.

**A row opens the post on those words**: the drawing is there first and the
paper turns over, the words whole, the ones that were looked for lit where
their ink is until they are written out. The drawing plays by itself the first
time it is turned back to. One in its wrapping paper is opened first.

Checks: `verify_findbloob.py` (in the merge gate) and `verify_socialbloobs.py`.

## 163. A maker's name on a drawing that has words (Dec 28; everybody's since Dec 29)

The signature: the owner's pick of twenty-one ways between a drawing and its
words (FUTURE.md 6az; DECISIONS.md, "The owner's answers: twelve yes, ten kept
for another day"). In place of the two tabs of section 161, the name of whoever
made it stands in the drawing's corner. Touched, the drawing's own lines become
its words; touched again, they go back.

**Who has it.** Everybody: whoever posts a drawing with words, and whoever looks at
one, signed in or not. For its first day it was the owner's alone, behind a row in
Settings; then "Yes, start with my name for everybody", and the row went, and with it
the last page of Blooby's with the two tabs. They are still Skribl's, for a host that
names nobody (`harness/nameless.py` serves this site so, for the suites that hold them).

**Whose name.** The one they signed; until they have, their first name as it is
now, in the Skribl hand, the owner's own letters (`signature.py` lettered); one in
letters no hand here has is written as their @handle, and still said as their name
to whoever hears the page.

**Signing it**, once, with a finger, on a strip of paper (`_sign.html`, `sign.js`).
The first drawing of theirs with words for everybody goes to its own page as any
post does, and the page asks: signed, the name goes from the strip to the drawing's
corner; "I'll sign later", and the drawing draws itself, and nobody asks again. In
Edit profile, any day: Your signature, Sign it yourself, or again, and Put the old
one back. What is kept is every line as it was written, how wide the pen was and how
quick (`POST /you/signature`, `social_signatures`, `signature.check`); what a page draws of it is made on
the site and can be made again, better. A new one is on every drawing of theirs from
the next page on, the old ones too.

**What the strip says** is said once, where it matters: "Everybody sees it, so a first
name is plenty." Somebody who had posted words before anybody could sign is asked at
their next, and never all at once. Privacy says what is kept of a name and of the
words, and who reads them; How it works has a row for each ("Read a drawing's words",
for members, since a visitor needs no account for it; "Sign your drawings"), and the
Pad's own says it under Bloob.

The strip is a paper with edges, one finger at a time, and forgives: a finger that
runs off it and is never said to have lifted (an iPhone does that), a sheet put away
by a slip with a name on it, a phone turned, one put away while it was on its way.

**Taken off.** A report's card shows the name its person signed, and an admin can
take that off alone (`/reports/unsign`): it is kept, shown to nobody, and Edit
profile says so to them; they can sign another. Somebody who leaves takes every one
of theirs with them.

**The first one anybody meets** (`nametip.js`) does it by itself, once, on Home, in
front of somebody who has stopped to look: the lines become the words, stand to be
read and go back, over a line in the TV tip's own card, "Touch a name to read what's
written". The first touch, key or scroll is theirs. Somebody who has touched one
already is told nothing.

**Where.** On every drawing that has words and is watched: Home, a post's page,
a profile, BloobToob, full screen, and the page its link opens. In the corner at
the bottom right, or where its maker slid it as they posted; what says how long it
took to draw steps to whichever end the name is not at. Not there while a drawing
draws itself: it is written as it ends, or is stopped.

**Sliding it** (`lib/postname.js`; the owner's "All yes", Dec 29). On the Post sheet
a finger takes hold of the name and carries it anywhere on the paper, and there it
stands on the post. It starts at the bottom right, and where something is drawn
there, or the words will lie there, it goes to the quietest corner of the finished
drawing by itself, in sight, and nothing else pressed on the sheet moves it. A tip says once, ever, that it slides, and the name slides a little and back
to show it. Where it was put is kept with the drawing; where it only went by itself
is found again the next time. The arrow keys move it too.

**How the words come** (`skribl/bloobs.py` COMES; the owner's yes to six ways, one
at a time, evening first). On the Post sheet the drawing has their name on it, in its
corner, in place of the two little tabs: touched, it shows what whoever meets it will
see. Under "Words appear when your name is touched", each way is a small picture of
that very drawing and those words; pressed, it plays on the big one, and goes with
the post. EVENING (`lib/evening.js`): the sky goes through its colours over the
drawing, any drawing, a photo too; the drawing is a silhouette; the stars come out,
one for each line of the writing, and each goes out as its letter is written from it.
In full screen the whole glass goes dark. Touched again it is morning.
THE TIDE (`lib/tide.js`): the water comes in over the drawing, two waves with their
white edges, and goes out from the words, on a paper washed clean; touched again it
comes in over them. In full screen it is one sea, from edge to edge.
STILL WATER (`lib/still.js`): the paper is water. Rings go out from the name, the
drawing sways as they pass under it, a photo too, and behind the third of them it is
the words, on clear lilac that calms to their own paper; touched again, rings go out
from it and leave the drawing. In full screen they cross the whole glass. The row of
small pictures goes sideways now that there are four: on a phone three and a good
part of the next.
THE WIND (`lib/wind.js`): a gust comes over the paper from the left; what is drawn
leans with it, lets go and streams across as threads, off the paper on the one side
and in again on the other, and settles as the words, a line of writing at a time. A
photo comes off in strands of its own colours. Touched again the wind has turned. In
full screen it blows across the whole glass. With it there are five pictures in the
row, more than a computer's sheet holds: a mouse has an arrow at whichever end there
is more of them (the Wrap row's own), and its wheel.
THE PEN (`lib/pen.js`): the drawing steps back, a small nib comes down where the
words begin and writes them, a letter after another, about as fast as they are read,
and is gone with the last. Touched again all of them go at once, and the drawing is
there. It is the quiet one, and meant to be: it is no bigger than a pen beside its
own writing, and goes nowhere that has nothing to be written on it. As a drawing is
signed the pen is seen for a moment where it would begin.

Checks: `verify_signed.py`, `verify_ways.py` for the ways and the Post sheet,
`verify_tide.py` for the tide, `verify_still.py` for still water, `verify_wind.py` for the wind and the row's arrows, `verify_pen.py` for the pen, `verify_nameplace.py` for where it stands, and `verify_signing.py` for the signing
and the first one met. Skribl's side of it: docs/INTEGRATION.md, "Their maker's
name, in place of the tabs".

## 164. Report a problem, and it arrives (Dec 29)

The owner, that morning: "When I hit report a problem, then copy info, where do
I report the problem?", and of what they had met, "Just that dead end". It copied
the details and said to send them, and never where.

    GET  /problems         a page to say it on, for anywhere that is not the Pad
    POST /problems         told: {words, details, place}
    POST /reports/problem  an admin marks one done

**In the Pad and Flip**, on their own pages and in a post: the ••• menu's Report a
problem is a sheet with one question, "What happened?", a row that opens on
everything that goes with it, and Send. It opens calm (no keyboard until the field
is touched), says that it was sent where Send was, and where it could not go keeps
the words, closed and opened again too. Never the drawing, its title or its sound.

**Anywhere else**: Settings' foot, the page somebody joins on, and the menu of a
drawing's link go to the site's own page for it. Signed out too, since not getting
in is a problem to have; ten a day from one person, or from one address.

**Where it lands**: Your Reports, after what people have reported, since that can be
hurting somebody. Who told it and where they were, their words, what their phone or
computer says folded under them, Write to them (a letter), and Mark it done. Running
Blooby and Settings count it with what waits. Done, it is deleted a month later; with
its teller's account it goes at once. Privacy says all of it.

No token is asked for, only that the page is the site's own: what is written is a line
in a queue that only admins read, and a page a phone has kept for no signal has an old
token, on the one day somebody needs this most.

Checks: `verify_problem.py`; and `verify_report.py` for the sheet where a host has said
nowhere. Skribl's side of it: docs/INTEGRATION.md, "Report a problem: where it goes".

## 165. Make says whether a drawing's words go with it (Dec 29)

Seen by Cal on Dec 28, a drawing with words showing no sign of them in Make itself,
and left for the owner as a question of look; drawn two ways on Dec 29, and the
owner's "Yes" was to the first. A drawing with words, attached in Make, has one more
quiet line under it, over who can draw back:
"Its words go with it · Change", or "Its words are just for you · Change". It says
what was left on the Post sheet, new or in an edit, and after a page is left and
come back to. A drawing with none says nothing, and nor does one posted before,
brought from Yours: it is posted as it is.

**Change** opens the editor over the sheet with its own Post sheet up, at that very
choice (`skribl:compose:sheet`, `on: 'words'`; `lib/postsheet.js` onWords), and what
is chosen comes back with the drawing. One place for the choice: a second one here
could have said another thing than the drawing's own.

**A drawing that is in the post already stays in it**: the sheet it is opened again on
starts at Add to a post, written words or none. It started at Post as art where nothing
was written yet, so its button would have posted the drawing there and then.

Check: `verify_bloobpost.py` 13.

---

## 166. Settings is a list of places (Dec 29)

The owner: "Some of the menus are huge, can they be more manageable?  Like menu with
submenu categories, so it more organized and things are more easily reachable." Settings
was eleven cards down one page, six screens of their phone with notifications on; signing
out was over four screens down. Their pick of two ways, A (DECISIONS.md, "The big menus,
made small").

**The list, `/you`.** Theme's switch where it always was, working there. Then a row for
each place, How it works' own row with the place's mark on the passkeys' tile, and under
its name what it is set to: Notifications, Watching, Your posts; Muted and blocked,
Passkeys, Signed in, and an admin's Running Blooby, which goes straight to its page. A
member's Invite a friend is over them all. Then Sign out of this phone, and at the foot
the rules, Report a problem and Delete my account.

**A place, `/you/<place>`**, is a page of its own: the cards that were in Settings, with
their words, none lost and none in two places. "New posts start as" and "Moving on your
page" are Your posts; "Signing out" is Signed in. A form in it comes back to it, saying
what it did. A way-back link lands on Passkeys, where the new one is, and the lost one to
remove.

**The way back** (`social.js`, BACK GOES WHERE YOU WERE; `data-within` on the arrow). A
place's arrow is the list, always: Back, where the list is the page before it; and else (a
form came back to it, a nudge opened it) the list takes its place. The list's own arrow
never leads into one of its places: come to from one, it goes where Settings itself was
come to from. And any arrow of the site that is its own address takes the place of the
page it leaves, so no two screens can send somebody round and round.

**On a desk** from 1150px the list stands at the left, 372px, and the place beside it, its
row lit; before any is opened, Watching. From 900 to 1149px there is not the room for
both: it is one or the other, the rail's Settings the way back.

**What a row says** is `social/places.py`'s to say, and nowhere else's. The page writes it;
the answer to a switch in Watching or Your posts carries it (`line`), so the list beside it
says the new one at once; a page of Settings the browser brings back as it was left is
asked for again (`you.js`), unless a name is half typed in it. Notifications' alone is `push.js`'s, from words the row carries, since
they are this device's: the kinds that are on, or Off on this phone, Turned off in this
browser, They come to the Home Screen app, Not in this browser. It says what it said the
last time from the first frame, and is put right when the site has answered; where it does
not answer, the row stays as it was. A browser that
cannot be nudged used to be shown nothing; its row and its place say so now.

Checks: `verify_socialsettings.py` 1, 9, 13 and 16, `verify_socialauth.py` 4, 8, 19 and 22,
`verify_socialpush.py` 7, and every suite that opened Settings opens the place it means.

---

## 167. The Post sheet's five buttons (Dec 29)

The sheet both editors post from had a row for each choice, one under the other: whose
the words are, how they come, Wrap, Viewers start at, Plays. For a drawing with words it
was 1,135px in a phone's 800. The owner picked B of "Two big menus, made small", with
five buttons.

**A button for each choice** (Words, Appear, Wrap, Speed, Plays), its mark over its name
over what is picked: With it, Tide, Finished or At 0:12 or Page 3 or a paper's own name,
Auto, Once. Under them is the row of whichever is up, the same row it always was, every
control in it. A button is there where its row is: no words behind the drawing, no Words
and no Appear; no speeds in a Flip; and where only one row is left (a wrap done again)
there are no buttons, and it stands alone. The first is up until somebody picks another,
and theirs is kept while the page is.

**It holds still.** Each row fits the sheet whole, on the owner's phone (402 by 812) and
their computer's window (1504 by 744), so nothing over the rows moves as one takes another's
place. On a desk the card grows and shrinks at its foot, gliding, and stands where its
tallest row has the window's room (`lib/postsheet.js` holdTop). The drawing is the size it
was on a phone, and larger on a short desk window (248 by 186 where it was 213 by 160). A
tall drawing under its two tabs gives a little of its height, so that who its words are for
stays in sight over Post.

**Appear is how the words come.** It was called Comes until the evening of the day it
was built: half of "how it comes", under a star over a wave, a bit of every way at once.
The owner picked A of "The Comes button": read along the row it says what it does, Words,
Appear, and its mark is that of the way that is picked (a line of the pen for Ink, a moon
for Evening, a wave for the Tide), one fading into the next. Its row says it whole:
"Words appear when your name is touched". A new way brings its own mark, in one row of
the sheet's own table (`_ways`, `skribl/_skribl_post.html`).

They are tabs: one stop for Tab, the arrows, Home and End between them
(`lib/postchoices.js`; `skribl/_skribl_post.html` writes the buttons and the rooms).

Checks: `verify_postchoices.py`; `verify_sheetstill.py` and `verify_sheetfit.py` hold the
sheet still and in its window, as before.

## 168. What a drawing shows, for somebody who can't see it (Dec 30)

The owner's "Yes" to A of "Describe a drawing" (DECISIONS.md, "Describe a drawing, built").

**Every drawing says something to a screen reader now.** With a few words of its maker's it
says those first, and then what a press does: "A cat sitting up very straight... Play Theo's
drawing, drawn in 32 seconds". With none, what it knows by itself: "Theo's drawing, in black,
pink and purple, drawn in 32 seconds. Play", or a Flip's pages. On Home, a post, a page of
somebody's, BloobToob, a comment and a letter; a tile of the Gallery and a small picture in a
quote are named with it; and its own link, and the picture a shared link shows, the post's or
the drawing's, say it too. One in its wrapping paper gives nothing away until it is opened. Two people's draw-back says its
maker's words, where there are any, and else what it always did (its colours are two
people's). One place composes all of it: `heard` in `social/words.py`, over Skribl's
`skribl.heard`.

**Nobody who can see is shown any of it.** No badge, no caption. A report shows it, whole, to
whoever answers the report, for nobody else has read it.

**Where it is written.** On the Post sheet, under Words, which is there for every drawing now
("None yet", then "Described"; with a Bloob on its back the button goes on saying who that is
for). On one that is posted, **Describe it** in your own ⋯, under Edit post: the same small
place, by the site's own sheet (`#tellSheet`, `social/_post.html`; `posts.js` DESCRIBE IT),
sent to `POST /p/<public_id>/told`, or `POST /b/<skribl_id>/told` for a drawing outside a post. It is not a new
version and the post is not marked edited: nothing anybody sees has changed. The players of
it that are on the page say the new words at once (`skribl:told`).

**There is no Cancel, and nothing to lose.** Closed in any way, what is written is kept. Words
that did not go stay on this device, under the address they are sent to (a drawing's own id is
another once its post is edited), until the site has them, and are in the box the next time; so
is half of a sentence, from an app that was put away. The line under the box says then that
they are not saved yet, and closed again with nothing pressed they are only looked at: what the
site has may be whole. They go one at a time, in the order they were written.
AND EDIT POST TAKES NOTHING OFF: a change to a post says what the words were as it was opened
beside what they are, so one that never touched them leaves what the post has by then
(`toldWas`; Skribl's `replace_post`), and this device's own copy of a change gives way too.
A comment's drawing, a letter's and a face take none, at any address.

Checks: `verify_told.py`.

## 169. Blooby leaps as a drawing goes up (Dec 30)

The owner: "I like it with the blooby jumping when the post goes through", then a Yes to "It's
posted" and to "Your very first drawing" on the page "Where Blooby turns up". So on the post's own
page, for its maker, once: he leaps out from behind the top of the drawing, his arms in the air,
and as he drops back the drawing begins to draw itself.

**Who is shown him.** A post's answer sends its maker to `/p/<id>?note=posted` (`posts.py`
JUST_POSTED: a new drawing, one as art, one with somebody's post under it, a draw-back, an older
drawing made a post, and the same one pressed twice; never words by themselves). `leaps()` lets him
leap there only for its maker, and for ten minutes; the address loses the note at once (`posts.js`),
so a reload, a Back and the address passed on are the page as any other. Nobody else's page has him,
or his files.

**And only at a moment** (Dec 31; the owner: "things that we do a lot we don't want Blooby showing up
repeatedly.  He should be sparse, but well placed at unique moments", then "Yes, make him rare that
way"). From the 30th to the 31st he leapt at every drawing. Now `leaps()` asks what this one is to its
maker: their very first drawing of their own (the big leap); their first flip (Skribl's word for a
kind, asked of their newest sixty, once, as a flip goes up); the first time they draw back on
somebody; and the first thing they put up after a month or more away (`AWAY_LONG`). Every other one
goes up by itself: the page has no file of his, and the drawing begins to draw itself as it comes.

**Where he leaps from** is measured, never worked out, since it turns on words that wrap and on the
drawing's shape. On a phone, the top of the drawing, at its right, where the head's words are not.
THE VERY FIRST of their own (a draw-back is half somebody else's, and a newcomer's hello to Blooby is
one) is a big leap, twice as wide, from behind the bar at the screen's foot, where that leaves the
drawing alone; under a tall one there is no such room, and he leaps twice. On a desk the drawing
stands at the very top of the window, so he comes up from the window's foot, under the talk, where a
new post has nothing yet.

**Never on the drawing, and nothing waits for him.** Not a dot of the drawing is different for him or
for his light. A tap goes through him. His picture is waited for a second and a half and no more; the
name of a first one with words is asked for as he drops back (section 163). With no motion wanted he
comes and goes as a fade and stands still between.

**His light.** His line is a dark ink and his shoes are two loops of it with nothing in them, so on a
dark page neither would show. A soft light stands behind all of him there, arms, head and feet, in
the lilac his icon has under him (`backlight.js`): on before he comes, off after, painted a dot at a
time with a speckle, as the splash's is, so that no phone makes stripes of it, and never on the
drawing: that stands in front of it. It is under the words at the drawing's head too, where a long
name reaches it, so they are as bright as they were. It is even behind his body, so that his line is dark on it all the
way round. By day the page is his light. `BloobyLight(him, o)` is there for wherever else he turns up.

**He is the splash's own strip** (`brand/blooby-splash-jump.webp`), so there is one Blooby that leaps.

Checks: `verify_leap.py`.

## 170. Blooby stands at the end of Home (Dec 30)

The owner's Yes to "The end of Home" on "Where Blooby turns up", and what they asked for on the
way there: no legs, his own arms, his shoes as they were first drawn, a light behind him in the
dark. After the last of the people you follow he stands on his purple pen line, as on his card,
over "You're caught up with the people you follow.", where a small tick is the rest of the time. He
waves, blinks, has a look about and taps his feet.

**Now and then** (Dec 31, "Yes, make him rare that way"). That line is come to every day, so he is
there a week or more after he was last met there, and the small tick is in his place between
(`him.js` turn(); `.is-his`). MET is in sight for a second and a half: a glimpse on the way past is
not. It is kept on the device (`blooby.met` in its localStorage), since the site has two cookies and
says so on its rules page, and nothing on the site watches one person; where nothing can be kept he
is never there. AND NEVER UNDER ANYBODY'S EYES: where that line is on the screen as the page comes it
stays as it is, and he comes another day.

**He is his own strokes.** `brand/him.webp` is all of him in pieces, each drawn by the real Pad:
his body, the arm at his side, the other in three moments of a wave, his eyes three ways, his
smile, his shoes, his line. `him.js` lays them on one canvas as they were drawn, so he can look
about and still be drawn by hand. `python3 harness/tools/blooby.py parts social/static` draws the
picture again and writes where each piece is into `him.js`.

**What he does in a place is a list** (`PLACES`): a number waits that long, a name is a thing he
does, `{ ... }` is how he is from then on. The other places he was given a Yes for (an empty
place, a blank canvas, the first draw-back, out of the Studio) are lines here, and what each of
them needs that this one didn't.

**Quiet about it.** His picture (80 KB) is asked for when he is near and not before. His room is
there from the start, so nothing on the page moves as he comes; not come, he is no gap. Out of
sight, or with the page put away, nothing of him runs. With no motion wanted he stands there,
still. He is nothing to a screen reader: the words say it.

**His light** (`backlight.js`, section 169) shows on a dark page alone: `--him-lit` is 1 there and
0 by day, so it holds however the theme was chosen, and as it is changed.

Checks: `verify_him.py`.

## 171. Blooby in an empty place (Dec 30)

The owner's Yes to "An empty place" on "Where Blooby turns up"; and, shown him waving there: "Is there a way to communicate ho hum nothing here rather than Blooby
saying hey what's up. Not sad but a little expectant?" So where there is nothing yet, he is waiting for it too. He looks over the button there for what there might be,
comes right up with his two round hands on it and his mouth level, and taps it with one of them, three times; looks aside, and back; blinks once; looks up to where the
first one would be; sighs; and a while later taps again. (Of three ways filmed: "Tapping the button. That's good", and "Maybe blink once". The others were his cheek on
his hand, and just his eyes.) Near him with a finger, or a mouse, and he ducks.

**Where.** Nothing in Activity ("Make a drawing"), no letters yet ("Write a letter"), and a new Studio. He is there instead of the small still picture of him those
pages had, in the same 82px, so nothing on them is further down than it was; a new Studio had none, and he has his own room there, under Draw and Flip and over the
quiet line. Once there is something there he isn't, and neither are his files (`_him.html`: `him('button')`, `him('line')`, `him_files()`).

**Where there is no button it is his own line he looks over**, drawn first, as a pen draws it: a new Studio, and Letters for somebody who has nobody yet to write to.
He taps it with the one hand: one at each end of a line is a small car.

**He is behind it.** What is under the edge isn't seen, his hands lie over the button's own edge, and a press on them is the button's. In the dark his light comes up
behind the button as he does, round, and goes as he goes; the words stand in front of it.

**Quiet about it**, as at the end of Home: out of sight, or with the page put away, nothing of him runs, and he goes down meanwhile, so that he comes again as he
came. With no motion wanted he is up, still, and doesn't duck. His picture not coming, the words and the button close up as if he had no place there. He is nothing
to a screen reader.

Checks: `verify_him.py` 6 to 10, his whole act read a step at a time by a clock of its own.

## 172. The first time somebody draws back on you (Dec 30)

The owner's Yes to "The first draw-back" on "Where Blooby turns up", and the shake taken out of it and the happy blink put in on the way ("Maybe make him blink happy
eyes"). The first time you open Activity after it, the very first draw-back there ever was on anything of yours has a card of its own over the list: "Theo drew back on
your drawing", "Your first one", and what they wrote with it. Blooby comes up from the foot of the card holding theirs, holds it still, and blinks with happy eyes,
twice and then a long one. The whole card opens it.

**Once.** Opening Activity is what makes it seen, so the next time it is a row as any other, under Earlier. It is the oldest one by somebody else, and only while that
is new to you: of two that came before you looked, the first; and none at all where that first one is one you can't see any more (taken down, by somebody muted or
blocked) or have hidden from your post (`activity.py` `_the_first`). Its own row is not there beside it.

**What he holds** is the draw-back's own sharp picture, whole whatever its shape: theirs over yours, or its wrapping paper where it came in one. His hands are on the
top corners of it, as on his Home Screen icon. `him_holding` in `_him.html`; `him.js` `holding`.

**In the dark** a light stands round behind his face and his hands (`--him-lit`, as anywhere he turns up), and stops short of the words. With no motion wanted he is
there with it, still. With his picture, or theirs, not coming, the card is its words and opens it all the same.

Checks: `verify_him.py` 11 and 12.

## 173. Out of the Studio, Blooby pulls the cloth off (Dec 30)

The owner's Yes to "Out of the Studio" on "Where Blooby turns up": "You've worked on a piece for days, and you release it. He pulls the cloth off." A piece released
from the Studio comes up on its own page with a cloth over it. He looks over the top of it, takes hold, has a look down at it, and pulls; the piece is there, whole,
for about a second, and then it draws itself.

**When.** The Studio's Release posts the piece with its draft's id, and where that draft was hers and has gone with it (`posts.py`, `drop_draft`) the address says
`note=released` instead of `note=posted`. `leaps()` hands its page the cloth, to its maker alone, once, for ten minutes, as it hands any other the leap (section
169). SOMEBODY'S VERY FIRST drawing has the big leap wherever it is from: that is once, ever.

**Covered from the start.** The page is sent covered (`is-covered`: the paper is bare, none of the drawing is seen), and `cloth.js` lays the cloth before the page is
first shown. Not a dot of the drawing is to be seen until he pulls. Its script never coming, it uncovers itself in three seconds.

**Where he is.** On a phone he looks over the drawing's top edge, as he leaps from behind it. On a computer the drawing stands at the very top of the window, so there he
is between the cloth and the paper: the cloth comes down a little for him, and he goes down with it. The paper is bare behind him, so he never stands on a drawing.

**Nobody waits who would rather not.** A touch on the cloth, or any key, and it is off at once. Its picture or his late, and the piece is simply there. With no motion
wanted he holds it, still, and they fade.

**The cloth is drawn by the Pad**, lilac with darker folds, one for each shape of paper (`brand/cloth-classic.webp`, `-wide`, `-square`, `-tall`) so that no line of
it is stretched; `python3 harness/tools/blooby.py cloth social/static/brand` draws them. The page brings the one nearest its drawing's shape.

Checks: `verify_cloth.py`.

## 174. A face that blinks (Dec 31)

The owner's "Yes" to "Shall I build Blinks for everybody's profile picture on Blooby, with 'Let it blink' in Your face?", the first of three ways pressed on a page
("A face that moves": it blinks, it is a Flip, its lines breathe). On somebody's own page their face draws itself, as it always has, looks at you, and now and then
it blinks. A finger kept on it shuts its eyes, and lifted, opens them; a mouse that comes to it is blinked at.

**Two lines.** Your face (the pen on it), and under how fast it draws, Let it blink: the face, large, and a pen in the inks it was drawn in. You draw your eyes once
more, closed, right over the open ones, and what is under a line goes as the line is drawn. It need not be eyes: whatever is drawn over a face, the face does (a
wink, a snail's horns pulled in). Undo gives back a line and what went for it; Pen makes it broad, and the paper is one of the inks, last, so anything can be
painted out. It says It blinks after that, and the same step draws them again or stops it. Lines not kept yet are noted on
the device (`blooby.blink.v1`, for that face alone), so a page a phone lets go takes nothing with it; what was stopped is noted the same, to be used again. On a page where its file did not come the row is not there.

**What goes** is Skribl's to find (`lib/faceframe.js` `under()`): each line the new one touches that is no bigger than an eye would be, and what lies in those, or
most of it. AN EYE THAT WAS PAINTED, WITH NOTHING PAINTED UNDER IT, takes the colour of the face round it, as a lid does, and leaves no hole of paper: asked of the
picture, a ring of places round the eye (`social/static/blink.js` `lids`).

**A lid between two drawings** (`lib/faceblink.js`). Down in 78 ms, shut for 70, up in 135; slower under a finger. It comes down over the open eye behind an edge that
is bowed as a lid is, and the line of the lashes rides on that edge to where it was drawn. It is drawn on the player's own canvas, only where the two differ, and put
back dot for dot, so a face that is not blinking is the very picture it always was.

**Kept beside the face, never in it.** `social_blinks` (`blink.py`): the lines, and which of the face's own are not there while they are, over ONE face. The face is not
posted again, and stopping it leaves nothing behind. A face you only add to (Edit this face) takes its closed eyes along, moved and sized with it; a new one starts with
its eyes open. It goes with its account. `POST /you/face-blink`, `{"face": the one it was drawn over, "blink": {"lines": [...], "gone": [...]} or null}`: 60 an hour.

**Where it does not.** Small faces are still everywhere, as they were. Where no motion is wanted, and for somebody whose drawings start with a tap, nothing moves and its
file is not asked for; nor is it by a page with no such face. Out of sight there is not even a timer, and taken off the page it lets go of everything. To a screen reader it is the face it was.

**For whoever answers a report** about a person, what their face does is on the card, whole, over the still of it, with a way to take that off alone (`POST /reports/unblink`: kept, shown to
nobody, the face untouched).

Your face's sheet stands 84px taller, and is held inside the window now, scrolling within itself where it is taller (a small phone; any phone on its side, where its top had
been above the screen since it was made).

Checks: `verify_blink.py`.

## 175. A Bloob's own door (Dec 31)

The owner's "Yes, a third door in Make", and "Yes to all" to its film: the first of five pieces of a Bloob as its own art (FUTURE.md 6az).

**Who has it.** Everybody, since a Bloob can be posted with nothing behind it (section 178), signed in or not; the site's admin had it alone for its first night. Nobody where a post takes no words
(`compose.py` `takes_bloobs`): two doors, that say what they do as they say it beside a third.

**Three doors of one size**, in Make (the composer, and the sheet somebody signed out has) and in the Studio: each its mark over its name, and what it does in three words. "It plays back." "It
moves." "It writes itself." A Bloob's mark is three lines of a hand, the last one violet with the pen's dot at its end (`_skribl_nib.html` `verse`).

**One paper, two doors onto it.** It is the Pad's, kept under the same name as Draw's, so what is drawn and what is written there are two sides of one thing. Draw opens it on the drawing and a Bloob on
the words (`composehost.js` `side`), whichever it was left on; but Draw never turns words alone to an empty drawing, which would look as if they had gone. New begins another on the side that is up.

**Ready from its first frame.** The pill at Bloob, the words' tools, and a field that can be typed in before any file of ours has come (`_skribl_words_first.html`); what is typed by then goes on
in ink under the same finger, and is kept if the page goes first. "Write anything", in the hand that says "Draw anything" on the other side, goes to mist after a moment; a small caret stays where the
writing begins. On a phone no keyboard is asked for until the paper is touched.

**The words' files come ahead** with the Pad's (`data-files`: the app's splash, a finger on Make).

Checks: `verify_bloobdoor.py`.

## 176. A draw-back rests sharp (Dec 31)

The owner, of their own draw-back on Home before play: "First looks low res?" It rested on the small card of both hands. The editors had sent a sharp picture of both all along
(`thumbnailLarge`), and it is kept now: `social_two_hands.large` (revision 7b2e9d41c6a3), served at `/hands/picture/<id>?w=l` by the same rules as the small one, which every small picture of it
goes on framing as a card.

- His lines alone are sent sharp too (`thumbnailOwnLarge`), and are his drawing's own sharp picture, in Skribl's keeping.
- **One posted before** has none. A page of whoever posted it makes it from its lines, once (`bothsharp.js`; `POST /hands/picture/<id>`, its maker's alone, never over one that is there), where what it
  makes is the picture the card already shows. Until then it rests on the card, as it did.
- No play is counted for that (`/hands/play/both/<id>?rest=1`).

Checks: `verify_sharpback.py`.

## 177. A Bloob's paper, as tall as its words (Dec 31)

The owner's "Your picks but canvas size should be pickable or expandable too", and "Yes to all" to how it was drawn (FUTURE.md 6az, "THE PAPER'S SIZE"). Only where the paper is the words'
own: opened by a Bloob's door, with nothing drawn on it. It is Skribl's (`editor_bloob.js` `sized`, `lib/bloobside.js` THE PAPER'S SIZE, `lib/bloob.js` `tallest`), so a host's door has it too.

- **As you write**: as tall as a few lines to begin with, and a line taller as a line more is written, its lower edge gliding there. Its top never moves, and no letter is ever another size. Past the
  window's foot, or 9:16, it scrolls.
- **Pulled**: its lower edge has the grip the drawers have. It goes with the finger, rests at each shape the Pad has with its name over the finger, and stops at its words. Left between two shapes, that
  is the least it is, and it goes on growing.
- **Picked**: in Size, under the letters' own: As you write, 16:9, 4:3, 1:1, 9:16. A shape is that shape, and more words than it holds scroll.
- Each is a step of Undo. The edge is a slider to a screen reader, its height said in words, with keys.
- Turned over with nothing written it is a paper to draw on, in the shape a drawing begins in. Turned over with words it stays as it is; drawn on, it keeps its size, and the edge and the shapes go.

What is kept is the drawing's own `canvasSize`, which a post carries as it does any drawing's, so every page that shows a drawing shows this one at its own height; and `grows` beside it (1; the height it was pulled to; or 0, a shape that was picked), which is said of no other paper, and is how one is known when it is come back to, a post of it that is changed too (section 178).

Checks: `verify_bloobpaper.py`.

## 178. A Bloob posted: on its own, or in front of a drawing (Jan 1)

The owner, Dec 31: "a bloob should post without art behind it. Also, you should be able to post bloob first, with art behind it. Either way.", and their yes to its pictures (FUTURE.md 6az): the
second of the five pieces. It is Skribl's (`skribl/bloobs.py`, `docs/INTEGRATION.md` "Its words in front, or nothing but them"), and a host's as much as ours.

**On its own.** Write, and Post is there. The sheet has its picture, a title and Post, and asks nothing of a drawing that isn't there: no speed, no wrap, nobody to keep it from, nothing to describe. It is
only as tall as that. The paper is posted as tall as its words need, whatever the window they were written in, with its foot left free for what a card says there.

**Which side is in front**, where there are both: the one that was begun first, until the round button beside the sheet's picture turns the paper over. It says what is in front ("In front / Bloob"), and
what is up in the picture is what people will meet. Kept with the piece. Just for me, the words are in front of nobody, and nothing asks. With the words in front "Words appear" is "Your drawing
appears", each way told the other way round; and nothing wraps them, since they are what shows before Play.

**Met** (Home, a profile, its own page, BloobToob, a shared link): already written. A card rests on a picture of the words, what is left of the drawing under them, or the night of Evening, and says
"writes itself"; a tap writes them out; their maker's name is written last, and takes them to the drawing. Where a post plays by itself, they do. Opened from a search, what was found is lit. Alone, no name
stands on them, for there is nothing to turn to, and their maker is not asked to sign. One longer than its paper goes to nothing at its foot, under the button, and is all there once it is written.

**Everywhere else its picture goes** it is the words already: a quote ("writes itself"), a tile, Activity, a link's picture. To a screen reader a Bloob in front is what it says, then "Play Juno's Bloob", and
the drawing is described once it is turned to. A tile of one says how many lines it is, and not how long the drawing behind it took (section 179).

**Changed, or posted again**, it opens on the side that is in front. In Make its button is "Edit Bloob", and under it "Its words are in front"; and the one that plays it stands under its words, in the
room their paper leaves there. Written signed out, Make asks "Post your Bloob?", and it is there when they have come in. In the Studio a piece that is only words so far stands as its words, is called one
("Bloob", and when it was begun, until it is named), says Keep writing, and is released from there (`list_drafts`' `line.words`).

**A paper's edge is what is on it.** A post's box keeps a pixel round its picture, in the paper's own color, so in Evening there was a light frame round the night, a white one on a dark page. Its ground is
the sky itself there now, hour by hour (lib/evening.js `edge`), with a drawing in front as well; and one that rests with its words in front runs to its edge itself.

**In the Gallery** one posted as art hangs among the drawings from the first day, with a title and its maker's name; a tap opens it, and it writes itself. A tile is another shape than its picture, and what
shows over and under it is what the picture stands on: the paper, or in the evening its sky (Skribl's `picture_ground`; `_gallery.html` `plate_ground`), on a tile, a quote and a list's small picture alike.
The box of one that plays is told of its drawing's own ground (`_post.html` `own_ground`), since a name can make it day.

**Drawing back** on one is section 179.

Checks: `verify_bloobfront.py`, `verify_bloobdoor.py`.

## 179. Drawing back on a Bloob, and what its tile says (Jan 1)

The owner, Dec 31: "Yes", to "Should somebody be able to draw back on a Bloob, with its words faint under their pen?"; and Jan 1, to its film and its pictures: "Yes" (FUTURE.md 6az, the fifth of the five
pieces, and the last of the fourth).

**Under the pen it is the words**, where they stand on the card, a third as dark as they were written. The pen is under a Bloob as it is under any drawing, on Home, a page, BloobToob and the strip. The
server writes her words out as the pen's own strokes (Skribl's `bloob_drawing`; `skribl/bloobink.py`), point for point what the page writes, so what lies there, what Make's sheet plays, what is posted and
everything that ever plays it are a drawing's, and none of them was taught what a word is.

**A paper has two sides, and you draw on the one you are looking at.** Turned over, the pen takes the other. The page says which is up (`posts.js` `sideUp`), `/p/<id>/drawback?side=` answers it and says
which it gave (`side`), and the post says it again (`draw_back_side`; `posts.under_the_pen`). What is begun on each side waits by itself (`compose.js` `backKey`). Nothing said, it is the side in front.
Words just for their maker are under nobody's pen, their maker's own either: it is the drawing they are on.

**It plays as hers, then yours**: her words written out in the time they take to read, three seconds at least and eight at most, and never slower than she wrote them (`drawback.overture`; `compose.js`
`joined` the same), then the drawing at its own pace, resting on both. They are on their own paper in its own color, whatever way they come: Evening is how a paper turns to them. Nobody is told a time for
them, since a post keeps none of when they were written: "Drawn in 8 sec", and "Mira + Theo · 8 sec" on its button. (Her hand is kept as 0 ms, and that is how a draw-back is known to answer words:
`drawback.on_words`.) With Two hands on, one on words is kept whole all the same.

**A Bloob's paper is as tall as its words**, so if she adds a line while somebody draws on them, it is another paper than theirs. Theirs is posted as it was drawn: her words, as they are now, are laid on the
paper it was begun on. Words taken back altogether are no longer there to answer. One longer than its paper is what its card shows of it, going to nothing at the foot.

**Words with a letter no lettering has** (an emoji, a line of Russian) are their own picture under the pen, whole, where they are in front; on a drawing's back they have none, and are what of them a pen wrote.
Where that is nothing, the pen takes the drawing; and alone, with no picture of them kept, "That one can’t be drawn back on yet."

**Nothing stays on the words.** The pill ("Drawing back on Mira’s") folds by itself once it has been read, where it lies on one; and its button stands at the paper's foot where the top corner has a word in
it (`lib/drawback.js` `aside`, `clear`). On a drawing both are as they were.

**It is called what it is**: "drew back on your Bloob" in Activity and on a phone's nudge, "Drew back on a Bloob" once hers is gone, "Draw-backs on Mira’s Bloob", "your own Bloob". Where the words hold for
either, they name neither: "That one isn’t open for draw-backs right now.", "What people drew back on most this week."

**In the Gallery** a tile of a Bloob in front says how many lines it is where a drawing's says how long it took ("Mira Lopez · 3 lines"), as they stand on its paper, the empty ones left out. Counted once, as it
is kept (`skribl_post_bloobs.lines`); one from before says the lines it was typed in.

Checks: `verify_bloobback.py`.

## 180. When a Bloob finishes (Jan 1)

The owner, Jan 1, about 10:10 AM: "Yes to both", the second of the two "the two buttons at a Bloob's end?", with its pictures (https://claude.ai/artifact/32U9SV6BKkoo9u16otyyZy).

**As at a drawing's end**, Watch again and Draw back come up once its words have written themselves out, where they are in front (`posts.js` `ended`, told by Skribl's `skribl:written`): on a card on Home and a
profile, and in BloobToob. Watch again writes them out from their first line; Draw back takes the words. Both go as it plays.

**In the foot of its paper, and never on a word.** A Bloob's paper has always had a margin there. One longer than its paper goes up it as it is written, and leaves that much free all the way now
(`lib/bloobwatch.js` `front`, `free`; `lib/twosides.js` `follow`), so its last line ends over the two. Pushed back up to be read again, it has words there: they step aside, where nobody can press them by
eye or by key, and are back at its foot.

**Beside its maker's name there is room for one**: Draw back on a card, at the left, and the name where it was. On the post's own page it is Watch again alone, as for a drawing (section 23: the bar has Draw
back, and lights up).

**On a paper narrower than the two** (most phones under 390px) there is a little less air in each, and where that is not enough there is one, Draw back, since a tap on the paper watches it again. Over a
Bloob's foot, which goes with its width, they stand as low as it takes. A drawing's end is the same there: the two had been cut off at the paper's edges since November (`posts.js` `place`).

**Where nothing rises**: on words on a drawing's back, which are there to be read; where its maker keeps drawing back to people they follow, for anybody else; and in full screen, whose band has Play and
Restart.

**The strip of draw-backs holds what is its own** (`.db-row`, `position: relative`). What stands over a tile, and the words only a screen reader says, had been held by the page: four draw-backs made it wider than
a phone, and the bar with Draw back in it was under the screen. Anything here that slides sideways wants the same.

Checks: `verify_bloobback.py` 11.

## 181. Two tabs, one post (Jan 1)

**Whichever is pressed first is done before the next one looks.** A change to a posted drawing gives the post another drawing and empties the one before it. A change, Delete, Back to your Studio, Describe it
and an admin's Take it down each read which drawing the post has and then did something to that drawing, so one that had read it a moment before another was done was working on a drawing that had gone. They
take the post's own row first now (`posts.hold_post`), and read it after.

**What a person sees** is the same buttons, doing what they say. Deleted in one tab as a change is saved in another: all of it is gone, or the change is told that the post has gone. Sent back to the Studio:
what was just saved is in the draft. Taken down: it is the drawing the post has by then that nobody sees.

**Somebody drawing back** holds the post as it is until theirs is posted, so the drawing they answered can't be emptied from under it. Any number of people at once; a change waits for them, and they for it.

**Nobody else waits**: a heart, a comment, a quote, a repost and a play of anything else go on as they did. And nobody waits for a slow phone: a change is here whole before the post is taken.

**What is put on a post as it goes** (a comment, drawn or not, or a quote) is there before it and goes with it, or is told that the post has gone; no drawing is left up on a post that isn't there. The six
small switches on a post (the eye, who can draw back, quote or comment, take my drawing out, hide a draw-back) are told so too, where they said the site was resting. An answer to a comment the same: written as
the comment is taken back, it is there, under its place (`comments.hold_comments`), or told that it has gone. It had been told it was up, and went with the comment.

**From a page that was open since before a change**: the drawing's Delete, its eye and its words do nothing and say that it has gone, where a Delete could take the drawing a post has by now. Wrap it again
and Edit open the drawing as it is now, and save to that. What an admin is asked about is the post, and Take it down hides all of it, though somebody had drawn back on it and the version they answered is kept.

**Somebody who deletes their account** takes along what they were making in another tab: their own row goes before their drawings do, and waits for whatever names them (`accounts.delete_person`).

**The order, for whoever adds a button**: POSTS, the oldest first, and all that hang on one (the quotes of it and of what was said on it, the draw-backs on it) in one go (`posts.hold_posts`); then COMMENTS, the
oldest first, a whole conversation at a time where one is taken back (`comments.hold_comments`, `retire`); then what hangs on a comment, or is kept beside a post; then DRAWINGS. Two that take two of these the
other way round stop each other, and one of two people is told that the site is resting. `hold_post(id, to=…)` says what for: to `change` it, to `take` it away, to `answer` it, or to put something `on` it, each
as little as will do. A POST THAT GOES IS TAKEN IN TWO STEPS (`drop_post`): in hand, what hangs on it lets go of it, and only then is nobody let near it. Somebody saving a quote of it has that one's row, and
PostgreSQL may ask for this one on their behalf, to see that it is there: of any row written twice in one request.

**All of a change, or none of it.** One that is refused (a song that can't be read) had kept its new words, and told the people they named, while its maker read that nothing was saved.

**An older drawing posted as it is deleted in another tab**: one of the two is done. It could leave a post with no drawing in it.

Checks: `verify_atonce.py` (on PostgreSQL; SQLite writes one at a time, so there is no such moment).

## 182. The line under a drawing, quiet (Jan 2)

The owner, of the full screen's quiet player and the line a post still had: "Also the player?  Should it stay the same or get quiet?"; "Ok on the player"; and with one in their
hand, on a page of ten drawings: "Player looks better calmer I think". Everywhere a drawing is on the site, a card, its own page, a comment, a letter, a draw-back's two hands, BloobToob, the
Studio and a Bloob's writing, what is under it is this (Skribl's: docs/INTEGRATION.md, "A quiet line"; `base.html` asks for it).

**One thin line in the drawing's own ink**, as deep or as pale as the page needs (light to dark and back it takes it again), as wide as the drawing; and **one small row** in the page's second
ink: play, where it is, the speed, the sound where there is some, again, the whole screen. 48px, where the bars and the words under them took 78. Nothing of it is on the drawing, and the drawing
has no Play on it from its first to its last line.

**Touched, the line opens** into the movement of the hand that drew it, and the clock stands over the finger. A finger has the whole width of the drawing and 74px of height, 26 of them over the
drawing's foot, where a tap is for what stands there (it pauses; a maker's name turns it over) and a finger that goes sideways has the line. **One that goes up or down is the page's**: a feed
pushed along by a thumb that set down on a line moves no drawing, where the bars had gone with it.

**At rest it says how it was made** ("Drawn in 24 sec", "Drawn in 15 sec + 5 sec", "60 pages", "Written in 4 sec"), beside the way to the whole screen, and its room stays as it was, so nothing
under it moves as somebody goes to press the heart. Its Play is in the row where nothing on the drawing says what comes next, and steps aside for Watch again.

**The hearts' dots are on the line itself**, 6px. What a song does ("With the drawing", "Normal speed") and "Long pauses skipped" are there as the speeds are open, over the drawing's foot.

**On a post's own page on a phone** the line goes along just over the answer bar: a tall drawing stands 18px clear of it, where it was 8.

**Where its files can't be had** the line there was is there, and does what it did.

Checks: `verify_quietline.py`.
