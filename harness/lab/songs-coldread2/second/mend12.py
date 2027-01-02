"""A mend for what the page says and where the room's line is, tried in the folder of copies (mut)."""
import sys
B, M = "/tmp/claude-0/s/828744287579/scratchpad/cold2/change/", "/tmp/claude-0/s/828744287579/scratchpad/cold2/mine/mut/"
js, html = "social/static/running.js", "social/templates/social/running.html"; a, h = open(B + js).read(), open(B + html).read()
if sys.argv[1] == "undo": open(M + js, "w").write(a); open(M + html, "w").write(h); print("as it was"); sys.exit()
def rep(t, x, y): assert t.count(x) == 1, (t.count(x), x); return t.replace(x, y)
h = rep(h, '<li class="key" data-songs="{{ s.songs }}"', '<li class="key" data-songs="{{ s.songs }}" data-spare="{{ s.spare }}"')
a = rep(a, """still = now.querySelector('[data-songs="0"]');""", """still = now.querySelector('[data-songs]');""")
a = rep(a, "return !!still;\n    }, function () { return false; });", "return !!still && +still.getAttribute('data-spare') > 0;\n    });")
a = rep(a, "if (moved || !left) tidy(null);", "if (moved || !left || +row.getAttribute('data-spare')) tidy(null);")
a = rep(a, "if (still) rest(only ? 'Some room is still to give back' : of, 'The database had it in use just now. Nothing is lost.',", "if (still) rest(only ? 'Some room is still to give back' : of, (left ? 'It plays as it did. ' : '') + 'The room is not given back yet: the database had it in use just now.',")
open(M + js, "w").write(a); open(M + html, "w").write(h); print("mended")
