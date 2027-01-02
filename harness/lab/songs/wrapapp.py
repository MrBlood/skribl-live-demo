"""The tree's own app on a pool of my saying (POOL_SIZE, POOL_OVER), and nothing else changed."""
import os, sys
sys.path.insert(0, os.getcwd())
import flask_sqlalchemy
was = flask_sqlalchemy.SQLAlchemy._make_engine
def made(self, key, options, app):
    if "POOL_SIZE" in os.environ: options = dict(options, pool_size=int(os.environ["POOL_SIZE"]), max_overflow=int(os.environ.get("POOL_OVER", 0)), pool_timeout=float(os.environ.get("POOL_WAIT", 30)))
    return was(self, key, options, app)
flask_sqlalchemy.SQLAlchemy._make_engine = made
if os.environ.get("WRAP_MORE"): exec(open(os.environ["WRAP_MORE"]).read())
from app import app, db   # noqa
