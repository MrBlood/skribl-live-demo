S, R, D, W, J, C, T, H = "skribl/storage.py", "skribl/room.py", "skribl/describing.py", "social/running.py", "social/static/running.js", "skribl/creation.py", "skribl/routes.py", "social/templates/social/running.html"
MUTS = {
 "N4 only the first song of a drawing is asked whether its letters are letters": (S, "            for v in songs:\n                base64", "            for v in songs[:1]:\n                base64", "11"),
 "N5 letters asked about are allowed to run on past their end": (S, 'base64.b64decode(v.strip().partition(",")[2], validate=True)', 're.fullmatch("[A-Za-z0-9+/=]*", v.strip().partition(",")[2]) or 1 / 0', "11"),
 "N9 rests asked before one is written and not after": (R, "        was = _again(s, i)\n        full = wants_rest(log)", "        full = wants_rest(log)\n        was = _again(s, i)", "17"),
 "N18 what was taken out is not written down": (S, "dict(strip_payload(post.payload_json), **{STRIPPED: True})", "dict(strip_payload(post.payload_json))", "11"),
 "N36 a drawing in somebody's hands as its song's turn comes ends the go": (S, "        moved += bool(post is not None and put_away(post))", "        went = bool(post is not None and put_away(post)); moved += went; more = more or not went", "13"),
 "N37 the sweep's own connection waits as long as anybody": (R, "SET lock_timeout = '5s'", "SET lock_timeout = '0'", "15"),
 "N38 closes: marked as broken and kept by the pool": (S, "        s.connection().detach()", "        s.connection().invalidate()", "18"),
}
