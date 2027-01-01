"""Somebody deletes their account; what they were doing in another tab is done and not committed that moment: is anything of theirs left? And a comment taken back as somebody answers it with a drawing."""
from kit import *
from collections import Counter
from skribl import moving
kit, zoe = person("kit", "Kit Vale"), person("zoe", "Zoe Lind"); DR = drawing(lines=[line("#e00000", (.2, .2), (.8, .2))]); n = 0
def tab(w):
    c = Asks(w).c; t = re.search(r"skribl_csrf=([^;]+)", " ".join(c.get("/skribl-pad", base_url=BASE).headers.getlist("Set-Cookie"))).group(1)
    return lambda verb, path, body: c.open(path, method=verb, json=body, headers={"X-Skribl-CSRF": t}, base_url=BASE, environ_base=addr()).status_code
def claims(w, tok):
    with app.test_request_context("/", base_url=BASE): g = moving.claim(tok, w[1]); db.session.commit(); return g["posts"]
DOES = {"posts from Skribl's own Pad (POST /api/skribls)": lambda w, x: x["tab"]("POST", "/api/skribls", {**drawing(), "visibility": "unlisted"}), "brings a drawing with a key into the account": lambda w, x: claims(w, x["tok"]),
        "a draft saved": lambda w, x: x["tab"]("POST", "/api/drafts", {"kind": "pad", "title": "D", "payload": {k: v for k, v in drawing().items() if not k.startswith("thumb")}}),
        "a new face": lambda w, x: Asks(w).ask("/you/face", {"payload": drawing()}).status_code, "a post goes Back to the Studio": lambda w, x: studio(x["pid"], w), "a letter to Kit": lambda w, x: Asks(w).ask("/letters", {"to": "kit", "payload": DR}).status_code}
for name_, act in DOES.items():
    said = Counter()
    for when in ("done", "reads"):
        for k in range(2):
            clear(); sql("delete from skribl_drafts"); n += 1; w = person(f"lo{n}", "Lo"); x = {"tab": tab(w), "pid": new(who=w)}
            sid, key = loose(None)
            with app.test_request_context("/", base_url=BASE): x["tok"] = moving.pack([{"id": sid, "tok": key}], [])["token"]; db.session.commit()
            s = race(lambda: act(w, x), lambda: leaves(w), "done") if when == "done" else race(lambda: leaves(w), lambda: act(w, x), "reads", "social_posts")[::-1]
            l = [u for u in up() if u["who"] == w[1]]; d = one("select count(*) from skribl_drafts where user_id = ?", w[1])[0]
            said[f"{'their tab first, held as it is done' if when == 'done' else 'the account first, held as it has read their posts'}: {s[0]}, account {s[1]}; of theirs left: {len(l)} drawing{' (a stranger: ' + str(play(l[0]['id'])) + ')' if l else ''}, {d} draft"] += 1
    print(f"{NAME:12} {name_}"); [print(f"        {v}x {k}") for k, v in said.items()]
said = Counter()
for first in ("Zoe", "Kit"):
    for k in range(3):
        clear(); a = new(); c = Asks(kit).post(f"/p/{a}/comments", {"words": "Oh!"})["comment"]
        z, kk = (lambda: Asks(zoe).ask(f"/p/{a}/comments", {"words": "Yes!", "answer_to": c, "payload": DR}).status_code), (lambda: Asks(kit).ask(f"/c/{c}/delete", {}).status_code)
        s = race(z, kk, "done") if first == "Zoe" else race(kk, z, "done")[::-1]
        l = [u["id"] for u in up() if u["who"] == zoe[1]]; said[f"{first} first: Zoe's drawn answer {s[0]}, Kit's comment taken back {s[1]}; comments left {one('select count(*) from social_comments')[0]}, Zoe's drawings up {len(l)}"] += 1
print(f"{NAME:12} HELD (done): a comment taken back as Zoe answers it with a drawing"); [print(f"        {v}x {k}") for k, v in said.items()]
bye()
