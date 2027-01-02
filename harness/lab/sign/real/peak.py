import sys, tracemalloc, subprocess
def run(tree):
    code = '''
import sys, tracemalloc; sys.path.insert(0, %r)
from skribl import describing as d
class St:
    rides = True
    def read(self, key): return (bytes(11_500_000), "audio/mpeg")
d._installed_media_store = lambda: St(); d.installed_store = lambda: St()
key = "a" * 64 + ".mp3"
import re
for cand in ("a"*64 + ".mp3", "a"*32 + ".mp3", "a"*40 + ".mp3", "ab" * 32):
    if d.KEY_RE.match(cand): key = cand; break
p = {"music": {"data": "/media/" + key}, "frames": [{"music": {"data": "/media/" + key}}]}
tracemalloc.start(); q = d.with_songs(p); a = tracemalloc.get_traced_memory(); print(len(q["frames"][0]["music"]["data"]), "peak", round(a[1] / 1e6, 1), "kept", round(a[0] / 1e6, 1))
''' % tree
    print(tree[-10:], subprocess.run([sys.executable, "-c", code], capture_output=True, text=True).stdout.strip() or "?")
run("/tmp/claude-0/s/369627140072/scratchpad/quiet"); run("/tmp/claude-0/s/369627140072/scratchpad/songs")
