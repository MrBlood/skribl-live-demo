S, R, D, W, J, C, T, H = "skribl/storage.py", "skribl/room.py", "skribl/describing.py", "social/running.py", "social/static/running.js", "skribl/creation.py", "skribl/routes.py", "social/templates/social/running.html"
MUTS = {
 "J1 pressed twice is two presses": (J, "    if (busy) return;\n", "", "14"),
 "J2 the share of it done is said of what is left": (J, "Math.round(100 * (all - toGo) / all)", "Math.round(100 * toGo / all)", "14"),
 "J3 signed out: pressed for ever": (J, "if (r.status > 400 && r.status < 429)", "if (r.status > 400 && r.status < 403)", "14"),
 "J4 the songs begun again from the start at every go on": (J, "stopped(e, 'It stopped partway', 'Go on'); });", "after = 0; stopped(e, 'It stopped partway', 'Go on'); });", "14"),
 "J5 after a rest the songs begin at the beginning": (J, "if (j.rests) later(step);", "if (j.rests) { after = 0; later(step); }", "14"),
 "J6 the room after a rest begins at the newest again": (J, "later(function () { tidy(j.before, all || j.written + j.left, true); }); return; }", "later(function () { tidy(null, all || j.written + j.left, true); }); return; }", "14"),
 "J7 stopped in the room, and what it says of the songs left": (J, "only = !left; goes = 0; stopped(e,", "goes = 0; stopped(e,", "14"),
 "S31 drop: left counts nothing": (S, '"left": songs_inside(), "more": more', '"left": 0 if not more else songs_inside(), "more": more', "13"),
 "S32 put_songs_away: no commit after one that could not be moved": (S, "        moved += bool(post is not None and put_away(post))\n        if commit is not None:\n            commit()", "        went = bool(post is not None and put_away(post)); moved += went\n        if commit is not None and went:\n            commit()", "13,12"),
 "S33 has_audio: unknown taken for none / for some": (S, "where(SkriblPost.has_audio.is_(True),", "where(", "13"),
 "S34 songs_ready: a no is kept too": (S, "            if hit:\n                _songs_ready[engine] = hit", "            _songs_ready[engine] = hit", "8"),
 "H1 no script where there is only room": (H, "{% if s.songs or s.spare %}<script", "{% if s.songs %}<script", "14"),
}
