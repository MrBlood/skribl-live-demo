"""ONE THAT LETS GO HALFWAY: something open since before, let go of N seconds after the press; and one that opens just after the press and stays. And the largest said to have nowhere to go, where it stands at the FRONT. e6.py <which>"""
from base import *
M = 1_000_000
def held(url): c = psycopg.connect(url); c.execute("select txid_current()"); return c
def site(label): u = fresh(label); ids = bulk(u, [400_000] * 200); gone(u, [i for n, i in enumerate(ids) if n % 8 >= 3], sweep=False); return u
if "half" in sys.argv:
    u0 = site("h"); name = u0.rsplit("/", 1)[1]
    for after in (.3, .8, 1.2, 2.0):
        u = copydb(name, "h"); h = held(u); q(u, "update skribl_posts set payload_json = (payload_json::text)::json where mod(id, 7) = 0"); was = letters(u); z = sizes(u)["table"]; t = threading.Timer(after + 2.3, lambda: (h.rollback(), h.close())); t.start(); x = page_press(u, PRESSES=2); t.join(); print(f"let go of about {after} s into it ({z} MB):\n{show(x)}; the same {letters(u) == was}", flush=True); dropdb(u)
    for when in (2.6, 2.9, 3.2):
        u = copydb(name, "h"); was = letters(u); z = sizes(u)["table"]; got = []; t = threading.Timer(when, lambda: got.append(held(u))); t.start(); x = page_press(u, PRESSES=3); t.join(); print(f"opened {when} s after the process began, and stays ({z} MB):\n{show(x)}; the same {letters(u) == was}", flush=True); got[0].close(); dropdb(u)
    dropdb(u0)
if "front" in sys.argv:
    u = fresh("front"); ids = bulk(u, [int(23.5 * M)] + [1 * M] * 22 + [100_000] * 10); gone(u, ids[1:23], sweep=True); print("a drawing of 23.5 MB at the very front, 22 MB of room behind it, ten small ones at the end:", sizes(u)); x = page_press(u, PRESSES=1); print(show(x), sizes(u))
    q(u, "update skribl_posts set payload_json = (payload_json::text)::json where id = any(%s)", ids[23:]); q(u, "vacuum (index_cleanup on) skribl_posts"); print("   ...and the ten small ones each written again by hand, and swept:", sizes(u)); dropdb(u)
