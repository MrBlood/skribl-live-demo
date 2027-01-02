from base import *
u = fresh("why"); P = people(CHANGE, u, ["boss", "m0"], admin=["boss"]); b = serve(CHANGE, u, 7405)
for i in range(3):
    print(P["m0"].post(b, "/posts", {"words": "now", "payload": drawing(f"m0 {i}", 200, photo=jpeg("p1", 400))}), P["m0"].post(b, "/posts", {"words": "now", "payload": drawing(f"m0 {i}", 210, photo=jpeg("p1", 400))}))
b.stop(); dropdb(u)
