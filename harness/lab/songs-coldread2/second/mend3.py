"""A mend for a press that makes the table larger, tried in the folder of copies (mut): the pass stops where a sweep has freed nothing. python3 mend3.py apply|undo"""
import sys
p = "/tmp/claude-0/s/828744287579/scratchpad/cold2/mine/mut/skribl/room.py"; o = open("/tmp/claude-0/s/828744287579/scratchpad/cold2/change/skribl/room.py").read()
if sys.argv[1] == "undo": open(p, "w").write(o); print("as it was"); sys.exit()
t = o
def rep(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
rep('''def _spare(s):
''', '''def _whole(s):
    """How large the drawings' table is, all of it."""
    return int(s.execute(sa.text("SELECT pg_total_relation_size('skribl_posts')")).scalar() or 0)


def _spare(s):
''')
rep('''    empty, held = _spare(s)
    some =''', '''    empty, held = _spare(s)
    was, seen = _whole(s), False
    some =''')
# (the first megabyte is a try: what was let go of has to have become room again before sixteen are written)
rep('''if since and since + (size or 0) > min(16_000_000, max(1_000_000, empty // 8)):''', '''if since and since + (size or 0) > (min(16_000_000, max(1_000_000, empty // 8)) if seen else 1_000_000):''')
rep('''            since, (empty, held) = 0, _spare(s)
            commit()
            if empty * 12 < held:''', '''            since, (empty, held), seen = 0, _spare(s), True
            grown = _whole(s) > was + 500_000
            commit()
            if grown or empty * 12 < held:''')
rep('''        commit()
        _sweep()
    left = 0 if enough''', '''        commit()
        _sweep()
        enough = enough or _whole(s) > was + 500_000      # (larger than it was: nothing let go of is room again, and each one more only adds to it)
        commit()
    left = 0 if enough''')
open(p, "w").write(t); print("mended")
