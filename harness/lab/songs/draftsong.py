"""A song in a post and in two drafts of its maker's; the button pressed to its end: how many copies there are, and what its page would say."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/687834978695/scratchpad/reader/mine")
from mylib import *
from base import fresh
url = fresh("drafts"); who = people(CHANGE, url, ["ana", "boss"], admin=["boss"]); a = Mine(LIVE, url, 7035); s_ = wav("mine", 2_000_000)
newpost(a, who["ana"], drawing(1, 300, music=tune(s_)))
for k in range(2): print("draft", [str(x)[:80] for x in skribl(a, who["ana"], {"payload": drawing(2 + k, 300, music=tune(s_)), "title": f"d{k}", "kind": "pad"}, path="/api/drafts")])
a.stop(); srv = Mine(CHANGE, url, 7036); out = press(srv, who["boss"]); print(told(out))
print("songs in the table", q(url, "select count(*), sum(size) from skribl_songs"), "; drafts with their own inside", q(url, "select count(*) from skribl_drafts where position('data:audio' in payload_json::text) > 0"), "; songs inside drawings", q(url, "select count(*) from skribl_posts where position('data:audio' in payload_json::text) > 0"))
srv.stop(); dropdb(url)
