"""What ONE database process holds as the button moves one long drawing's song, as somebody plays that drawing (main's way and the change's), and as its room is given back: RssAnon at the most."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/687834978695/scratchpad/reader/mine")
from mylib import *
url = rig.PG + "/c4_day"
CODE = '''
import os, sys, json, re, threading, time
sys.path.insert(0, os.getcwd())
from app import app, db
import sqlalchemy as sa
import skribl.storage as st
from skribl.models import SkriblPost
from skribl.storage import put_away
from skribl.room import _again
def anon(pid):
    try: return int(re.search(r"RssAnon:\\s+(\\d+)", open(f"/proc/{pid}/status").read()).group(1)) / 1024
    except Exception: return 0
def weigh(name, f):
    with app.test_request_context():
        db.session.execute(sa.text("select 1")); pid = db.session.execute(sa.text("select pg_backend_pid()")).scalar(); db.session.commit()
        pid = db.session.execute(sa.text("select pg_backend_pid()")).scalar(); m, stop = [anon(pid)], threading.Event()
        def look():
            while not stop.is_set(): m.append(anon(pid)); time.sleep(.002)
        t = threading.Thread(target=look); t.start(); a = time.monotonic(); r = f(); db.session.commit(); took = time.monotonic() - a; stop.set(); t.join()
        print(f"{name}: {m[0]:.0f} -> {max(m):.0f} MB, {anon(pid):.0f} after; {took:.2f} s; {r}", flush=True)
    db.engine.dispose() if False else None
with app.test_request_context(): db.session.execute(sa.text("select 1")); db.session.remove()
def fresh():
    with app.app_context(): db.engine.dispose()
L = 311
fresh(); weigh("a play of it, its song inside (main's read)", lambda: len(db.session.execute(sa.select(SkriblPost.payload_json).where(SkriblPost.id == L)).scalar_one()))
fresh(); weigh("its song moved (put_away)", lambda: put_away(db.session.get(SkriblPost, L, options=[sa.orm.defer(SkriblPost.payload_json)])))
fresh(); weigh("a play of it once moved, the drawing alone", lambda: len(db.session.execute(sa.select(SkriblPost.payload_json).where(SkriblPost.id == L)).scalar_one()))
fresh(); weigh("written again (_again)", lambda: _again(db.session, L))
'''
r = subprocess.run([PY, "-c", CODE], cwd=CHANGE, env=env_for(url), capture_output=True, text=True); print(r.stdout, r.stderr[-800:] if r.returncode else "")
