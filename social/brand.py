"""THE NAMES, IN ONE PLACE (the owner's naming brief, Dec 16: "Please keep
Blooby as the product name and the mascot's name throughout beta. Make it
possible to change either name independently in the future").

Five values, each its own, and everything the site says of them is made
from them, never typed again:

  app_name        THE PRODUCT: every page's title ("Gallery — Blooby"), the
                  homepage's, a link's preview, the app on a Home Screen, a
                  passkey's prompt, a nudge's title, the words that name the
                  site on its pages ("Sign in to Blooby"), and the name
                  Skribl's own pages wear at the site's address (app.py)
  mascot_name     THE CHARACTER: the one who waves, draws his card and has
                  his own account; "Say hi to Blooby." is him, not the site.
                  Both are "Blooby" today; a page about him says this one
  public_website  the site's public address as a link preview names it (the
                  homepage's og:url). What people are shown, NEVER an
                  address the site uses: its own links, sign-in, passkeys,
                  the API and any staging keep the request's own address
                  (security.public_origin), and nothing here reads this
  tagline         the homepage's headline, its last two words drawn under
                  with the hand's flourish
  title_suffix    the homepage's title, after the product's name

And the full-screen feed's name (the owner's developer notes v3, Dec 16:
"Only one label is being tested"):

  flows_name          "Flows": the way in's name (the mark at the top of a
                      phone's Home, Gallery and Search, and a desk's rail
                      tab), the viewer's tab ("Flows — Blooby"), its name
                      at its top and its heading for a screen reader
  flows_preview_name  "BloobToob": the name on trial, said in those places,
                      with a TV for the way in's mark and "bloobtoob." in
                      Blooby's hand at the viewer's top (since Dec 19), only
                      where the app's config says BLOOBTOOB_PREVIEW is True
                      (flows_ui, below). Off, nothing of it shows.
  flows_address, flows_preview_address
                      its page's address under each of them, "flows" and
                      "bloobtoob" (the owner, Dec 21: "I noticed the address
                      still says /flows not /bloobtoob"). The one of the name
                      in force is the page and the other lands on it
                      (watch.py), so taking the name back takes the address
                      back too. Values of their own, not made from the names:
                      a name may gain a space or change its mind, and an
                      address people have shared must not move with it

Server and client read the same values: templates through the `brand`
global and `flows_ui` (social/__init__.py), scripts through what the page
says (no script keeps a copy), the Home Screen app through the manifest, and
Skribl's pages at the site's address through app.py's brand resolver.

CHANGING ONE needs a deploy, not a build: the values are read as the site
runs, so the next start says the new name everywhere it is made from them.
What a change does NOT reach (docs/SOCIAL-SITE.md, section 130): pictures
with the name drawn in them (the Home Screen icon's "blooby." card, the
wordmark at the top, the splash's and the editors' drawn hello), the
mascot's account and bio already in the database (first.py makes them once),
and whatever people wrote. Internal names stay as they are: the `blooby`
handle, file names, storage keys, `window.BloobySplash`.
"""
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class Brand:
    app_name: str = "Blooby"
    mascot_name: str = "Blooby"
    public_website: str = "https://blooby.app"
    tagline: str = "Drawings that draw themselves"
    title_suffix: str = "Draw, Animate & Share"
    flows_name: str = "Flows"
    flows_preview_name: str = "BloobToob"
    flows_address: str = "flows"
    flows_preview_address: str = "bloobtoob"

    def page_title(self, label):
        """A page's tab: "Gallery — Blooby"."""
        return f"{label} — {self.app_name}"

    def on(self, label):
        """A public page's own tab and preview, which name somebody first:
        "Ana Ruiz on Blooby"."""
        return f"{label} on {self.app_name}"

    @property
    def home_title(self):
        """The homepage's tab and preview: "Blooby — Draw, Animate & Share"."""
        return f"{self.app_name} — {self.title_suffix}"

    @property
    def home_description(self):
        """The homepage's description and preview."""
        return f"Draw on {self.app_name}, watch each stroke play back, and make flipbooks to share with friends."

    @property
    def tagline_parts(self):
        """The headline in two: what comes before the flourish, and the last
        two words it is drawn under ("Drawings that", "draw themselves")."""
        words = self.tagline.split()
        return " ".join(words[:-2]), " ".join(words[-2:])


#: The brand the site says. One value to change for either name; a test swaps
#: it for one of its own (verify_brand) and puts it back.
BRAND = Brand()


def current():
    """The brand the site says now (BRAND, read at each use, so a swap
    reaches every page at once)."""
    return BRAND


class _Said:
    """The brand as a template reads it (`brand.app_name`,
    `brand.page_title("Gallery")`): the current one at each read."""

    def __getattr__(self, key):
        return getattr(current(), key)


said = _Said()


#: THE SWITCH FOR THE NAME ON TRIAL (notes v3): app.config[PREVIEW] = True,
#: a Python True and nothing else, set on the app after it is made and
#: before it answers. Absent, False or anything else: Flows. Read from the
#: app's config alone (app.py loads no config from the environment), so no
#: setting on the host turns it on, and taking it away needs nothing else:
#: no table, no stored preference and no file holds the name.
#: ON SINCE DEC 16 (the owner: "I want bloobtoob live"): app.py's
#: create_app() sets it, so the site says BloobToob; taking that one line
#: away says Flows again.
PREVIEW = "BLOOBTOOB_PREVIEW"


@dataclass(frozen=True)
class FlowsUI:
    """The full-screen feed's way in as a page draws it: its name, its
    address (watch.py), and whether they are the name on trial's (its TV at
    the top and in the rail, base.html; its name in Blooby's hand at the
    viewer's top, watch.html)."""
    preview: bool
    name: str
    address: str


def flows_ui(config):
    """The feed's name from an app's config: the name on trial where
    config[PREVIEW] is True, else Flows. Filters and who may see what are
    not this module's: only the words, the mark and the address change."""
    preview = config.get(PREVIEW) is True
    now = current()
    return FlowsUI(preview, now.flows_preview_name if preview else now.flows_name,
                   now.flows_preview_address if preview else now.flows_address)


#: WHEN THE FEED'S WAY IN MOVED to the TV at the top of a phone's page (Dec 19,
#: the owner's "All yes" to the top-bar mock): the end of that day, Mountain
#: Time. Until then it was a chip at the end of Home's row.
TV_MOVED = datetime(2026, 12, 20, 7, 0, tzinfo=timezone.utc)


def tv_tip(joined):
    """Whether the TV's tip is for this person: "BloobToob lives here now"
    tells of a move, so it is for people who knew where it was. Somebody who
    joined after the move never saw the chip, and their first look at Home
    had a note about a move from before they came (the owner's yes, Dec 24,
    to E on the page "Blooby, walked"). `joined`: when their account was made
    (a time SQLite kept with no zone is UTC); None, no tip."""
    if joined is None:
        return False
    if joined.tzinfo is None:
        joined = joined.replace(tzinfo=timezone.utc)
    return joined < TV_MOVED
