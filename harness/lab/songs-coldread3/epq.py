"""A drawing written again (_AGAIN) in the very moment somebody else's change of the same row is kept: whose drawing is there after? The statement is held between its own view of the table and its taking of the row (a sleep put in its WHERE, nothing else changed)."""
from common import *
sys.path.insert(0, CHANGE); import re as _re
src = open(CHANGE + "/skribl/room.py").read(); m = _re.search(r'_AGAIN = sa\.text\((.*?)\)\n\n', src, _re.S); sql = eval("(" + m.group(1) + ")").replace(":i", "%(i)s"); print(sql)
held = sql.replace("WHERE id = %(i)s FOR NO KEY", "WHERE id = %(i)s AND pg_sleep(1.5) IS NOT NULL FOR NO KEY"); assert held != sql
url = newdb("epq"); migrate(CHANGE, url); i = put(url, [300_000])[0]
for what in ("changed in place", "its title and its plays alone", "taken back"):
    got = []
    T = threading.Thread(target=lambda: got.append(q(url, held.replace("%(i)s", str(i))))); T.start(); time.sleep(.6)
    if what == "changed in place": q(url, "update skribl_posts set payload_json = '{\"new\": \"one\"}'::json where id = %s", i)
    if what.startswith("its title"): q(url, "update skribl_posts set title = 'now', views_total = views_total + 7 where id = %s", i)
    if what == "taken back": q(url, "delete from skribl_posts where id = %s", i)
    T.join(); print(what, "-> rows written", got, "; there now:", q(url, "select left(payload_json::text, 40), title, views_total from skribl_posts where id = %s", i))
