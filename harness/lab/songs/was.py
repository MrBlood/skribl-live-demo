"""What main answers for every drawing of my copy of the site: mine/work/was.pkl"""
import sys, os
sys.path.insert(0, "/tmp/claude-0/s/687834978695/scratchpad/reader")
os.environ["KEEP"] = "1"
from lib import *
from before import ask_all
url = rig.PG + "/" + os.environ.get("DB", "c4_day")
P, MADE = pickle.load(open(os.environ.get("PKL", "day.pkl"), "rb"))
a = serve(LIVE, url, int(os.environ.get("WASPORT", 7010)))
try:
    sids = [r[0] for r in q(url, "select public_id from skribl_posts order by id")]
    got = ask_all(a, P["boss"], sids)
    print(len(got), collections.Counter(v[0] for v in got.values()))
    pickle.dump(got, open(os.environ.get("OUT", "mine/work/was.pkl"), "wb"))
finally: a.stop()
