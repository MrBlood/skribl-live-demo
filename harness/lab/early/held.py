"""The site, as boot.sh made it, its two editors' own files (app.js, flip.js) held back by a switch: /__lab/shut and /__lab/go. held.py PORT"""
import os, sys, threading
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from app import app
gate, inner = threading.Event(), app.wsgi_app
gate.set()
def site(env, start):
    at = env["PATH_INFO"]
    if at in ("/__lab/shut", "/__lab/go"):
        (gate.set if at.endswith("go") else gate.clear)()
        start("200 OK", [("Content-Type", "text/plain"), ("Cache-Control", "no-store")])
        return [at.encode()]
    if at.rsplit("/", 1)[-1] in ("app.js", "flip.js"):
        gate.wait(150)
    return inner(env, start)
app.wsgi_app = site
app.run(host="127.0.0.1", port=int(sys.argv[1]), threaded=True, debug=False)
