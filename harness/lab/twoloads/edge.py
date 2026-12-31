"""A suite, untouched, with what a busy machine does to the browser it drives: in the page as served the mist's file comes 1.3 s late (so the words stay a little longer),
and in the page whose sheets come through a route each pause is a quarter of a second longer than asked (so they have gone)."""
import sys, time, runpy
from playwright.sync_api import Browser, Page
nc, rt, wt = Browser.new_context, Page.route, Page.wait_for_timeout
RAW, HELD = set(), []
def new_context(self, *a, **k):
    c = nc(self, *a, **k)
    def late(route):
        if id(route.request.frame.page) not in RAW: HELD.append(1); time.sleep(1.3)
        route.continue_()
    c.route("**/lib/inkmist.js*", late)
    return c
def route(self, *a, **k):
    RAW.add(id(self)); return rt(self, *a, **k)
def pause(self, ms):
    return wt(self, ms + 250 if id(self) in RAW else ms)
Browser.new_context, Page.route, Page.wait_for_timeout = new_context, route, pause
sys.path.insert(0, 'harness'); sys.argv = [sys.argv[1]]
try: runpy.run_path(sys.argv[0], run_name='__main__')
finally: print('held', len(HELD), 'raw pages', len(RAW))
