"""A tree served on a port: serve.py TREE PORT (its database and keys from the environment)"""
import os, sys
sys.dont_write_bytecode = True
tree, port = sys.argv[1], int(sys.argv[2])
sys.path.insert(0, tree)
os.chdir("/tmp/claude-0/s/642407649465/scratchpad/coldread")
from werkzeug.serving import make_server
import logging; logging.getLogger("werkzeug").setLevel(logging.CRITICAL)
import app as A
import social.security as security
for b in list(security.LIMITS): security.LIMITS[b] = (10 ** 9, security.LIMITS[b][1])
if os.environ.get("SHOW"): print("serving", tree, A.app.blueprints["skribl"].skribl_media_store.__class__.__name__, flush=True)
make_server("127.0.0.1", port, A.app, threaded=True).serve_forever()
