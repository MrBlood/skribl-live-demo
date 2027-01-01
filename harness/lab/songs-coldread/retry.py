"""A post whose address is taken four times running, its song put in each time; and one whose five tries all fail."""
from lab import *
import logging; logging.disable(logging.CRITICAL)
import skribl.creation as C
from skribl import create_post, SkriblUnavailable
with app.test_request_context("/", base_url=BASE):
    first = create_post({**drawing()}, author_id=juno[1]).public_id; db.session.commit()
    real = C.secrets.token_urlsafe
    def run(taken, seed):
        n = {"k": 0}
        class S:
            def __getattr__(self, a): return getattr(__import__("secrets"), a)
            def token_urlsafe(self, k):
                if k != 8: return real(k)
                n["k"] += 1; return first if n["k"] <= taken else real(8)
        C.secrets = S(); p = drawing(); p["frames"][0]["music"] = tune(wav(seed, 2_000_000)); t = time.time()
        try: got = create_post(p, author_id=juno[1]).public_id
        except SkriblUnavailable: got = "unavailable"
        db.session.commit(); return got != "unavailable", n["k"], round(time.time() - t, 2)
    print("four taken:", run(4, "r4"), "five taken:", run(5, "r5"))
print("songs", one("select count(*) from skribl_songs")[0], "orphans", len(orphans())); N.SRV.shutdown()
