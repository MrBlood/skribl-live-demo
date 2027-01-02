"""A host that says how patient its connections are as each is made (SET lock_timeout on connect): what they are after the room was given back. And what the host's call does where there is nothing to give, again and again."""
import os, sys
sys.path.insert(0, "/tmp/claude-0/s/828744287579/scratchpad/cold2/mine")
from lib import *
url = copydb("cold2_moved"); code = """
import os, sys
sys.path.insert(0, os.getcwd())
from app import app, db
import sqlalchemy as sa
from skribl import give_room_back
with app.test_request_context():
    @sa.event.listens_for(db.engine, "connect")
    def patient(c, _r):
        with c.cursor() as k: k.execute("SET lock_timeout = '3s'")
        c.commit()
    ask = lambda: db.session.execute(sa.text("show lock_timeout")).scalar()
    print("@@ before:", ask()); db.session.commit(); at = None
    while True:
        g = give_room_back(before=at, commit=db.session.commit); at = g["before"]
        if not g["more"]: break
    print("@@ after:", ask()); db.session.commit()
"""
r = subprocess.run([PY, "-c", code], cwd=CHANGE, env=env_for(url), capture_output=True, text=True); print([l for l in r.stdout.splitlines() if "@@" in l] or r.stderr[-800:]); dropdb(url)
