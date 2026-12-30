"""How it works' pages, sent once the Pad or Flip is up (Dec 26; FUTURE.md 6ay
18b, "drawing first": the owner's "How it works out of the first open first").

THE PAGE IS ASKED FOR EVERY TIME THE PAD OPENS, never kept, so what is in it is
waited for every time. Two fifths of it were How it works: every tool and every
setting in words, a card for each example and the little book, for a drawer
nobody opens before they can draw. So those pages are a file of their own now
(_skribl_help.html, rendered here), which the page names by its content and
asks for once it is up and idle (_skribl_vendor.html, skriblLoadHelp). It puts
them where they always stood, and How it works' scripts start on them after it.

    GET <static folder>/help/pages/<which>.js?v=<its content>

IN THE STATIC FOLDER'S OWN ADDRESSES, so everything that already treats a file
of Skribl's rightly treats this one so, with nothing new to learn: a browser
keeps it for a year, a CDN may too, and THE SERVICE WORKER KEEPS IT FOR A PHONE
WITH NO SIGNAL (sw.js isHashedFile, whichever version of the worker is on the
phone), for as long as a page it kept names it.

IT IS RENDERED, NOT A FILE ON DISK, because its words follow the host's brand
and whether anybody is signed in (brand.py page_words). So its address is the
hash of what it says, worked out as the page is rendered; and a request for it
renders it again and answers with that. The same words, the same hash: kept
for good. Any other (signed out since, or a page of the build before): what is
true now, and not kept, as a stale ?v= of a file is answered. Nothing is
remembered between the two, so any worker of any server can answer.

`which` says what the page is, where that changes the words: a drawing in a
host's composer, and Your hand, keep nothing in a Studio; and whether the
posts made there take the words on the back of the paper (`-bloob`). What they
say of reading those turns on whether the host gives names (models.names_given).
"""
import gzip
import hashlib

from flask import current_app, render_template, request, url_for

from .brand import page_brand, page_words
from .models import names_given
from .studiolink import page_studio

#: which: (Flip's, inside a host's composer, on Your hand, what its paper's back does: "stays" with the drawing, "goes" with its post, or there is none)
WHICH = {"how-pad": (False, False, False, "stays"), "how-pad-bloob": (False, False, False, "goes"), "how-pad-hand": (False, False, True, None),
         "how-pad-post": (False, True, False, None), "how-pad-post-bloob": (False, True, False, "goes"),
         "how-flip": (True, False, False, "stays"), "how-flip-bloob": (True, False, False, "goes"),
         "how-flip-post": (True, True, False, None), "how-flip-post-bloob": (True, True, False, "goes")}

#: What stands between the template's three parts.
BETWEEN = "<!--/-->"


def _quoted(html):
    """The markup as a script's own text (a template literal: its quotes stay as they are, so it packs as it did)."""
    return "`" + html.strip().replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${") + "`"


def script(which, brand, studio):
    """The file's bytes: it puts How it works' pages in the drawer the page holds, once, and says so ('skribl:help' on
    the document) to what dresses a part of them: the Help cards switch's words (lib/learncard.js), Recolor's drop in
    the pen's colour (lib/recolor.js)."""
    flip, post, _hand, back = WHICH[which]
    under, full, book = render_template(
        "skribl/_skribl_help.html", kind="flip" if flip else "pad", W=page_words(brand, flip),
        skribl_brand=brand, skribl_studio=studio, bloob=back, in_post=post, names=names_given()).split(BETWEEN)
    return ("(function(d){var w=d.getElementById('helpDrawer'),p=w&&w.querySelector('.help-drawer-inner'),"
            "l=d.getElementById('helpLost');if(!p||d.getElementById('helpWatch'))return;if(l)l.remove();"
            "p.insertAdjacentHTML('beforeend'," + _quoted(under) + ");"
            "w.insertAdjacentHTML('beforeend'," + _quoted(full) + ");"
            "w.insertAdjacentHTML('afterend'," + _quoted(book) + ");"
            "d.dispatchEvent(new Event('skribl:help'))}(document));").encode()


def _bust(body):
    return hashlib.sha256(body).hexdigest()[:8]


def address(bp, which, brand, studio):
    """Where the page being rendered asks for them (`brand` and `studio` as the page itself has them)."""
    return url_for(f"{bp.name}.skribl_help_pages", which=which, v=_bust(script(which, brand, studio)))


def register(bp):
    @bp.get(bp.static_url_path + "/help/pages/<which>.js")
    def skribl_help_pages(which):
        """How it works' pages for the Pad or Flip, as a script that puts them in its drawer."""
        if which not in WHICH:
            return current_app.response_class("", status=404, mimetype="text/javascript")
        _flip, post, hand, _back = WHICH[which]
        body = script(which, page_brand(composing=post), None if post or hand else page_studio())
        same = request.args.get("v") == _bust(body)
        resp = current_app.response_class(body, mimetype="text/javascript")
        # The words of security.pack, which knows files on disk: kept for good only by its real content.
        resp.headers["Cache-Control"] = "public, max-age=31536000, immutable" if same else "no-cache"
        if request.accept_encodings["gzip"] > 0:
            resp.set_data(gzip.compress(body, 6))
            resp.headers["Content-Encoding"] = "gzip"
        return resp
