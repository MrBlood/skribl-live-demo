IP = "skribl/static/inlineplayer.js"; TS = "skribl/static/lib/twosides.js"
B = [
 ("ip-back", IP, "players[i] !== me && players[i] !== me.back && ", "players[i] !== me && ", "4"),
 ("ts-back1", TS, "B.player.back = me; me.back", "me.back", "4"),
 ("ts-back2", TS, " me.back = B.player;", "", "4"),
]
