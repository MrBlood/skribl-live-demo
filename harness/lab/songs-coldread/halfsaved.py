from lab import *
import logging; logging.disable(logging.CRITICAL)
pid = Asks(juno).post("/posts", {"words": "as it was", "payload": drawing()})["post"]
r = Asks(juno).ask(f"/p/{pid}/edit", {"words": "changed", "payload": {**drawing(), "frames": [dict(drawing()["frames"][0], music={"data": "data:audio/wav;base64,AAAA"})]}})
print(TREE.rsplit("/", 1)[-1], "a change refused:", r.status_code, r.get_json(), "| its words now:", one("select words, edited_at from social_posts where public_id = ?", pid)); N.SRV.shutdown()
