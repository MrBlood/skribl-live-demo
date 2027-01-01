"""What other people put on Juno's post (none of these asks for its row but a comment and a quote) as she deletes it, or sends it Back to her Studio, a 6 MB song in it: what each is told, how long it waits, and what is left."""
from kit import *
from collections import Counter
import statistics
import social.accounts as acc
why = Counter(); _r = acc._resting
def resting(j):
    t = str(sys.exc_info()[1]).replace("\n", " "); m = re.search(r"\(psycopg\.errors\.(\w+)\)", t); why[m.group(1) if m else type(sys.exc_info()[1]).__name__] += 1; return _r(j)
acc._resting = resting
kit, zoe = person("kit", "Kit Vale"), person("zoe", "Zoe Lind"); DR = drawing(lines=[line("#e00000", (.2, .2), (.8, .2))]); raw = wav("po", int(os.environ.get("SIZE", "6000000")))
def ask(path, body, keep=()):
    def f(p):
        r = Asks(zoe).ask(path.replace("$", p), {k: (p if v == "$" else v) for k, v in body.items()}); j = r.get_json() or {}
        return " ".join([str(r.status_code), *(f"{k}={j.get(k)}" for k in keep if k in j), str(j.get("error") or "")]).strip()
    return f
ACTS = {"a heart": ask("/p/$/like", {"liked": True}, ("liked",)), "a bookmark": ask("/p/$/bookmark", {"bookmarked": True}, ("bookmarked",)), "a repost": ask("/p/$/repost", {"reposted": True}, ("reposted",)),
        "stop hearing about it": ask("/p/$/quiet", {"quiet": True}, ("quiet",)), "a comment": ask("/p/$/comments", {"words": "Oh!"}), "a drawn comment": ask("/p/$/comments", {"words": "Oh!", "payload": DR}), "a quote": ask("/posts", {"words": "Look", "quote": "$", "payload": DR})}
G = int(os.environ.get("GOES", "10"))
for does, f in (("Back to her Studio", studio), ("Delete", delete)):
    for name_, act in ACTS.items():
        said, took, js = Counter(), [], Counter()
        for k in range(G):
            clear(); pid = with_song(raw)
            def z():
                time.sleep(.03); a = time.time(); r = act(pid); took.append(time.time() - a); return r
            s = free([lambda: f(pid), z], .004, k); said[s[1]] += 1; js[s[0]] += 1
        print(f"{NAME:12} {does:18} | {name_:22} {dict(said)} | waited {statistics.median(took):.2f} s, longest {max(took):.2f} | {dict(js)}")
print("   the refusals:", dict(why)); bye()
