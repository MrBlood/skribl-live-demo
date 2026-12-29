"""WORDS FOUND AS SOMEBODY REMEMBERS THEM: the one pattern a search is made of,
here for a drawing's own words (bloobs.py) and handed to a host for its posts
and its people's names (docs/INTEGRATION.md, "Finding what a drawing says").

    any_accent(words)   a regular expression for SQLAlchemy's regexp_match and
                        for Python's re: `words`, whatever the capitals and the
                        accents, in what is looked for and in what is written

CAFE FINDS CAF\u00c9, AND CAF\u00c9 FINDS CAFE (the owner's "All yes", Dec 29). An
accent is looked past and never looked for: somebody in a hurry leaves it off,
a phone puts it on. So each letter is spelled as every one that is that letter
with an accent or without, in both cases, and an accent of its own after it
(as a Mac writes one in a file's name) is stepped over.

SPELLED OUT, AND NOT ASKED OF THE DATABASE: which capital is which small letter
is a database's own to say, by the language it was made in, and one made in
none (PostgreSQL's "C") knows only a to z. A pattern that names them reads the
same everywhere, SQLite's as PostgreSQL's.

Only what is an accent: a letter that is another letter in its own language and
not a marked one (\u00f8, \u0142, \u00df, \u0111) is itself, as is every sign that is no
letter, which is only that sign and never a pattern's own.
"""
import functools
import re
import unicodedata

#: The accents a letter can wear (Unicode's combining diacritical marks).
_FROM, _TO = "\u0300", "\u036f"
_ACCENT = f"[{_FROM}-{_TO}]*"
#: Where the letters are that wear them: Latin, Greek and Cyrillic, and the two signs that are letters again (K, \u00c5).
_WHERE = ((0x41, 0x250), (0x370, 0x530), (0x1E00, 0x2000), (0x212A, 0x212C))


def _bare(c):
    """A letter without its accents; anything else as it is."""
    d = unicodedata.normalize("NFD", c)
    return d[0] if len(d) > 1 and all(_FROM <= m <= _TO for m in d[1:]) else c


def _small(c):
    """The one small letter that a letter is, its accents aside."""
    k = _bare(c).casefold()
    return k if len(k) == 1 else _bare(c).lower()


@functools.lru_cache(maxsize=1)
def _letters():
    """{a small bare letter: every letter that is it}."""
    all_ = {}
    for a, b in _WHERE:
        for c in map(chr, range(a, b)):
            if c.isalpha():
                all_.setdefault(_small(c), []).append(c)
    return {k: "".join(v) for k, v in all_.items()}


def letter(c):
    """The pattern of one letter, or of one sign."""
    if not c.isalnum():
        return re.escape(c)
    same = _letters().get(_small(c))
    if same is None:      # (a letter from anywhere else: its two cases, where it has them)
        same = "".join(sorted({c} | {v for v in (c.lower(), c.upper()) if len(v) == 1}))
    return f"[{same}]{_ACCENT}"


def letters(words):
    """The letters and the signs of `words`, one by one, an accent that stands by itself left out."""
    return [c for c in unicodedata.normalize("NFC", words) if not _FROM <= c <= _TO]


def any_accent(words):
    """The pattern that finds `words` (the header). Nothing to look for finds everything, as a search for nothing does."""
    return "".join(map(letter, letters(str(words or ""))))
