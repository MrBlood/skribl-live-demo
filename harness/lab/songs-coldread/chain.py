"""The two chains as a start runs them: the live version's tables, then the first half's `upgrade head` over them while the live one serves, then the live one started again."""
import os, sys, subprocess, time, uuid
import psycopg
base = "postgresql://skribl:skribl@127.0.0.1:5432"; name = "own_chain_" + uuid.uuid4().hex[:8]; here = os.path.dirname(os.path.abspath(__file__))
with psycopg.connect(base + "/postgres", autocommit=True) as c: c.execute(f'create database "{name}"')
env = dict(os.environ, DATABASE_URL=f"{base}/{name}", SECRET_KEY="x", PYTHONDONTWRITEBYTECODE="1", SKRIBL_STAND_IN="0")
def up(tree, *a):
    t = time.time(); r = subprocess.run([sys.executable, "-B", "-m", "alembic", *(a or ("upgrade", "head"))], cwd=tree, env=env, capture_output=True, text=True, timeout=55); return r.returncode, round(time.time() - t, 1), (r.stdout + r.stderr).strip().splitlines()[-1][-150:]
S1 = "/tmp/claude-0/s/642407649465/scratchpad/songs"
try:
    print("live:", up(here + "/live")); print("first half over it:", up(S1)); print("again:", up(S1)); print("live put back:", up(here + "/live"))
    with psycopg.connect(f"{base}/{name}") as c:
        print(c.execute("select version_num from alembic_version").fetchall(), c.execute("select attname, attstorage from pg_attribute where attrelid = 'skribl_songs'::regclass and attnum > 0").fetchall())
finally:
    with psycopg.connect(base + "/postgres", autocommit=True) as c: c.execute(f'drop database "{name}" with (force)')
