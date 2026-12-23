"""A database of a suite's own, on the engine the job is run on.

WHY (Dec 22 to 23, docs/THREE-DAYS.md "Before the story"). About forty suites,
most of them the site's, boot a server of their own so that each starts with
nobody in it. Every one handed its server a sqlite file, whatever DATABASE_URL
said. So CI's postgresql jobs ran them on sqlite a second time, the same way,
and main never checked what signed-in people do on the kind of database
blooby.app runs on (walked by hand on Dec 22: nothing broke; the gap was in the
checks). A suite that asks here gets a sqlite file where the job's database is
sqlite, or none is named, and a fresh database of its own on the job's
PostgreSQL where DATABASE_URL names one, dropped as the suite ends.

    OWN = owndb.fresh(os.path.join(TMP, "site.db"))
    ENV = dict(os.environ, DATABASE_URL=OWN.url, ...)      # the suite's own server
    con = OWN.connect()                                    # the suite's own look inside
    con.execute("select handle from social_people where id = ?", (pid,)).fetchall()

THE SERVER RUNS ON THE REAL THING. On PostgreSQL the suite's server gets an
ordinary database: nothing is added to it that the app could lean on.

THE SUITE'S OWN LOOK INSIDE IS SQLITE-SHAPED ON BOTH, so one row of a suite
reads the same on either engine and its assertions are written once:
- `?` marks its values, as sqlite3's do;
- a row comes back as sqlite gives it: a true or false as 1 or 0, a time as
  the text SQLAlchemy keeps in sqlite ("2026-12-22 21:04:05.123456"), JSON as
  its text, bytes as bytes;
- the few sqlite functions the suites' own statements use (datetime('now',
  '-2 days'), strftime, julianday, hex, ifnull) are there for THIS connection
  alone, in a schema of their own (`owndb_lens`) that only it has on its
  search path. The app's connections never see them, so app code that leaned
  on a sqlite function would still fail on PostgreSQL, as it should.
What is not the same is said by the engine itself: a statement PostgreSQL
refuses (a true-or-false column set to 1, a "double-quoted" string) is a line
of the suite to write so that both take it (True, 'single quotes').

WHAT STAYS ON SQLITE, on purpose: a suite's other files (a migration chain run
on an empty file, a copy of a database, a host of its own) are about sqlite
files or about the chain, and CI runs the chains on PostgreSQL in a step of
their own (harness.yml, "Verify the migration chain on PostgreSQL").
`OWNDB_ENGINE=sqlite` keeps everything on sqlite whatever DATABASE_URL says.
"""
import atexit
import datetime
import decimal
import json
import os
import re
import sqlite3
import subprocess
import sys
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

#: What a suite catches where a row may not be written twice, on either engine.
IntegrityError = (sqlite3.IntegrityError,)
#: And where the database itself refuses (locked, no such table).
OperationalError = (sqlite3.OperationalError,)
try:
    import psycopg
    IntegrityError = IntegrityError + (psycopg.errors.IntegrityError,)
    OperationalError = OperationalError + (psycopg.errors.OperationalError, psycopg.errors.ProgrammingError)
except ImportError:  # the lock has it; a box without it reads everything on sqlite
    psycopg = None

_PG = ("postgresql://", "postgresql+psycopg://", "postgres://")


def server():
    """The PostgreSQL this job runs on (DATABASE_URL), as `postgresql://…` with
    no database's name, or None: sqlite, nothing named, or OWNDB_ENGINE=sqlite."""
    if os.environ.get("OWNDB_ENGINE", "").strip().lower() == "sqlite" or psycopg is None:
        return None
    url = os.environ.get("DATABASE_URL") or ""
    if not url.startswith(_PG):
        return None
    for spelt in _PG:
        if url.startswith(spelt):
            url = "postgresql://" + url[len(spelt):]
            break
    return url.split("?", 1)[0].rpartition("/")[0]


# The sqlite functions the suites' own statements use, for the suite's own
# connection alone (see the docstring). Times are UTC without a zone, as the
# app keeps them.
_LENS = r"""
create schema if not exists owndb_lens;
create or replace function owndb_lens.datetime(text) returns timestamp language sql stable as
  $$ select case when $1 = 'now' then date_trunc('second', now() at time zone 'utc') else $1::timestamp end $$;
create or replace function owndb_lens.datetime(text, text) returns timestamp language sql stable as
  $$ select owndb_lens.datetime($1) + $2::interval $$;
create or replace function owndb_lens.datetime(text, text, text) returns timestamp language sql stable as
  $$ select owndb_lens.datetime($1) + $2::interval + $3::interval $$;
create or replace function owndb_lens.datetime(timestamp) returns timestamp language sql immutable as
  $$ select date_trunc('second', $1) $$;
create or replace function owndb_lens.datetime(timestamp, text) returns timestamp language sql immutable as
  $$ select date_trunc('second', $1) + $2::interval $$;
create or replace function owndb_lens.julianday(timestamp) returns double precision language sql immutable as
  $$ select extract(epoch from $1) / 86400.0 + 2440587.5 $$;
create or replace function owndb_lens.julianday(text) returns double precision language sql stable as
  $$ select owndb_lens.julianday(owndb_lens.datetime($1)) $$;
create or replace function owndb_lens.hex(bytea) returns text language sql immutable as
  $$ select upper(encode($1, 'hex')) $$;
create or replace function owndb_lens.hex(text) returns text language sql immutable as
  $$ select upper(encode(convert_to($1, 'utf8'), 'hex')) $$;
create or replace function owndb_lens.ifnull(anyelement, anyelement) returns anyelement language sql immutable as
  $$ select coalesce($1, $2) $$;
create or replace function owndb_lens.strftime(text, timestamp) returns text language sql immutable as
  $$ select to_char($2, replace(replace(replace(replace(replace(replace(replace($1,
       '%Y', 'YYYY'), '%m', 'MM'), '%d', 'DD'), '%H', 'HH24'), '%M', 'MI'), '%S', 'SS'), '%f', 'SS.MS')) $$;
create or replace function owndb_lens.strftime(text, text) returns text language sql volatile as
  $$ select owndb_lens.strftime($1, case when $2 = 'now' then clock_timestamp() at time zone 'utc'
                                         else $2::timestamp end) $$;
create or replace function owndb_lens.strftime(text, text, text) returns text language sql stable as
  $$ select owndb_lens.strftime($1, owndb_lens.datetime($2, $3)) $$;
create or replace function owndb_lens.strftime(text, timestamptz) returns text language sql stable as
  $$ select owndb_lens.strftime($1, ($2 at time zone 'utc')::timestamp) $$;
create or replace function owndb_lens.datetime(timestamptz) returns timestamp language sql stable as
  $$ select date_trunc('second', $1 at time zone 'utc') $$;
create or replace function owndb_lens.datetime(timestamptz, text) returns timestamp language sql stable as
  $$ select date_trunc('second', $1 at time zone 'utc') + $2::interval $$;
create or replace function owndb_lens.julianday(timestamptz) returns double precision language sql stable as
  $$ select owndb_lens.julianday(($1 at time zone 'utc')::timestamp) $$;
create or replace function owndb_lens.moment(text) returns timestamp language sql volatile as
  $$ select case when $1 = 'now' then clock_timestamp() at time zone 'utc' else $1::timestamp end $$;
create or replace function owndb_lens.moment(text, text) returns timestamp language sql volatile as
  $$ select owndb_lens.moment($1) + $2::interval $$;
"""

# A WHOLE MOMENT, AS SQLALCHEMY KEEPS ONE IN SQLITE: the suites plant times as
# strftime('%Y-%m-%d %H:%M:%f000', 'now', '-2 days'), which is text there and
# is put in a time's column. PostgreSQL takes no text for a time, so that one
# spelling is read as the time it means (owndb_lens.moment). Any other format
# is text on both, as it was written.
_MOMENT = re.compile(r"strftime\('%Y-%m-%d %H:%M:%f000',\s*")


def _plain(v):
    """One value as sqlite would hand it back."""
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, datetime.datetime):
        if v.tzinfo is not None:
            v = v.astimezone(datetime.timezone.utc).replace(tzinfo=None)
        return v.strftime("%Y-%m-%d %H:%M:%S.%f")
    if isinstance(v, datetime.date):
        return v.isoformat()
    if isinstance(v, (dict, list)):
        return json.dumps(v)
    if isinstance(v, decimal.Decimal):
        return int(v) if v == v.to_integral_value() else float(v)
    if isinstance(v, memoryview):
        return bytes(v)
    if isinstance(v, uuid.UUID):
        return str(v)
    return v


class _Rows:
    """What `execute` hands back: sqlite3's cursor as the suites use it."""

    def __init__(self, cur, con=None):
        self._cur = cur
        self._con = con
        self.rowcount = cur.rowcount

    @property
    def lastrowid(self):
        """sqlite3's: the id the row just put in was given. Asked straight
        after the insert, as the suites ask it."""
        try:
            return self._con.execute("select lastval()").fetchone()[0]
        except Exception:  # noqa: BLE001 -- no sequence gave a value: sqlite3 says None too
            return None

    def _has(self):
        return self._cur.description is not None

    def fetchall(self):
        return [tuple(_plain(v) for v in r) for r in self._cur.fetchall()] if self._has() else []

    def fetchone(self):
        r = self._cur.fetchone() if self._has() else None
        return None if r is None else tuple(_plain(v) for v in r)

    def __iter__(self):
        return iter(self.fetchall())


_QMARK = re.compile(r"\?")


class _Pg:
    """A PostgreSQL connection that takes the suites' statements as sqlite3's
    does: `?` for a value, rows as sqlite shapes them (see the docstring)."""

    def __init__(self, dsn, timeout):
        # EACH STATEMENT IS ITS OWN (autocommit), which is the nearest thing to
        # how the suites' statements land on sqlite: a `create trigger` sent
        # through a helper that never commits is there at once, as sqlite3
        # leaves it, and a statement the database refuses (a row written
        # twice) does not hold up the next one. `commit` is then a no-op.
        self._con = psycopg.connect(dsn, connect_timeout=max(5, int(timeout or 5)), autocommit=True)
        self._con.execute("set search_path = public, owndb_lens")
        self._con.execute("set time zone 'UTC'")     # a time with no zone is UTC, as the app keeps them

    @staticmethod
    def _spell(sql, args):
        # A literal % (a LIKE's) is doubled only where values are sent with the
        # statement: psycopg reads % then, and not otherwise.
        sql = _MOMENT.sub("owndb_lens.moment(", sql)
        if args is None:
            return sql
        return _QMARK.sub("%s", sql.replace("%", "%%"))

    def execute(self, sql, args=None):
        if args is not None and not isinstance(args, (tuple, list, dict)):
            args = tuple(args)
        if args is not None and len(args) == 0:
            args = None                  # sqlite3 takes () for "no values"; psycopg would still read every %
        return _Rows(self._con.execute(self._spell(sql, args), args), self._con)

    def executemany(self, sql, seq):
        seq = [tuple(a) for a in seq]
        cur = self._con.cursor()
        cur.executemany(self._spell(sql, ()), seq)
        return _Rows(cur, self._con)

    def commit(self):
        self._con.commit()

    def rollback(self):
        self._con.rollback()

    def close(self):
        self._con.close()

    def backup(self, dst):
        """sqlite3's `src.backup(dst)`, for the rows that read a COPY of the
        suite's database as a sqlite file (SQLite's own cascade switched off,
        a query's plan on SQLite): `dst`, a sqlite3 connection to a new file,
        gets the tables as the app makes them on sqlite, the way the suite
        made its own, and every row of this database as sqlite keeps it."""
        path = dst.execute("pragma database_list").fetchall()[0][2]
        env = dict(os.environ, DATABASE_URL="sqlite:///" + path)
        env.setdefault("SECRET_KEY", "owndb-copy-" + uuid.uuid4().hex)
        subprocess.run([sys.executable, "-c", "from app import app, db; app.app_context().push(); db.create_all()"],
                       cwd=ROOT, env=env, check=True, capture_output=True, timeout=180)
        tables = [r[0] for r in dst.execute("select name from sqlite_master where type = 'table'"
                                            " and name not like 'sqlite_%'").fetchall()]
        for t in tables:
            there = {r[0] for r in self._con.execute(
                "select column_name from information_schema.columns where table_schema = 'public'"
                " and table_name = %s", (t,)).fetchall()}
            cols = [r[1] for r in dst.execute(f'pragma table_info("{t}")').fetchall() if r[1] in there]
            if not cols:
                continue
            named = ", ".join('"%s"' % c for c in cols)
            rows = self._con.execute(f'select {named} from "{t}"').fetchall()
            dst.executemany(f'insert into "{t}" ({named}) values ({", ".join("?" * len(cols))})',
                            [tuple(_plain(v) for v in r) for r in rows])
        dst.commit()
        self._con.commit()

    # `with con:` as sqlite3 means it, as far as it can be: the connection
    # stays open (each statement has landed already).
    def __enter__(self):
        return self

    def __exit__(self, kind, exc, tb):
        return False


class Own:
    """One database of a suite's own. `engine` is "sqlite" or "postgresql";
    `url` is what its server's DATABASE_URL should be; `path` is the sqlite
    file when it is one."""

    def __init__(self, path, label="suite"):
        self.path = path
        self.engine = "sqlite"
        self.url = f"sqlite:///{path}"
        self._admin = self._dsn = self.name = None
        base = server()
        if base:
            name = "own_" + re.sub(r"[^a-z0-9]+", "_", label.lower())[:28].strip("_") + "_" + uuid.uuid4().hex[:8]
            with psycopg.connect(base + "/postgres", autocommit=True, connect_timeout=10) as c:
                c.execute(f'create database "{name}"')
            self.engine, self.name = "postgresql", name
            self._admin, self._dsn = base + "/postgres", base + "/" + name
            self.url = self._dsn
            with psycopg.connect(self._dsn, autocommit=True, connect_timeout=10) as c:
                c.execute(_LENS)
            atexit.register(self.drop)

    def connect(self, timeout=10):
        """The suite's own look inside: sqlite3's connection, or one that
        takes the same statements on PostgreSQL."""
        if self.engine == "sqlite":
            return sqlite3.connect(self.path, timeout=timeout)
        return _Pg(self._dsn, timeout)

    def raw(self):
        """Everything the database holds, as bytes, for a row that asks that a
        secret is in NO table: the sqlite file itself; on PostgreSQL every row
        of every table as its text, and every bytes column as its bytes."""
        if self.engine == "sqlite":
            with open(self.path, "rb") as fh:
                return fh.read()
        out = []
        with psycopg.connect(self._dsn) as c:
            tables = [r[0] for r in c.execute(
                "select table_name from information_schema.tables where table_schema = 'public'"
                " and table_type = 'BASE TABLE'").fetchall()]
            for t in tables:
                out.extend(r[0].encode() for r in c.execute(f'select t::text from "{t}" t').fetchall())
                for (col,) in c.execute("select column_name from information_schema.columns where table_schema ="
                                        " 'public' and table_name = %s and data_type = 'bytea'", (t,)).fetchall():
                    out.extend(bytes(r[0]) for r in c.execute(f'select "{col}" from "{t}"').fetchall() if r[0] is not None)
        return b"\n".join(out)

    def columns(self, table):
        """A table's column names, in the order it was made with (sqlite's
        `pragma table_info`, asked of either engine)."""
        con = self.connect()
        try:
            if self.engine == "sqlite":
                return [r[1] for r in con.execute(f"pragma table_info({table})").fetchall()]
            return [r[0] for r in con.execute(
                "select column_name from information_schema.columns where table_schema = 'public'"
                " and table_name = ? order by ordinal_position", (table,)).fetchall()]
        finally:
            con.close()

    def copy_to(self, path):
        """A copy of this database as a sqlite file at `path`, for the rows
        that ask SQLite its own (its cascade switched off, the chain run down
        over rows that stand in its way): SQLite's own VACUUM INTO where this
        is sqlite; on PostgreSQL the tables as the app makes them on sqlite,
        and every row."""
        if os.path.exists(path):
            os.remove(path)
        con = self.connect()
        try:
            if self.engine == "sqlite":
                con.execute("vacuum into ?", (path,))
            else:
                dst = sqlite3.connect(path)
                try:
                    con.backup(dst)
                finally:
                    dst.close()
        finally:
            con.close()

    def as_sqlite(self, env, path):
        """The settings for a probe that asks SQLite ITS OWN (a query's plan,
        in SQLite's words): `env` as it is where this database is sqlite; on
        PostgreSQL, `env` pointed at a sqlite copy of it made at `path` (the
        tables as the app makes them, every row), so the row reads the same
        thing on both, and CI's postgresql lane keeps it."""
        if self.engine == "sqlite":
            return env
        if os.path.exists(path):
            os.remove(path)
        dst, con = sqlite3.connect(path), self.connect()
        try:
            con.backup(dst)
        finally:
            con.close()
            dst.close()
        return dict(env, DATABASE_URL="sqlite:///" + path)

    def drop(self):
        """Take the database away (PostgreSQL; a sqlite file goes with its
        folder). Whoever still holds it is put off first: the suite's server
        is stopped by an atexit of its own, in an order nobody promises."""
        if self._admin is None:
            return
        admin, self._admin = self._admin, None
        try:
            with psycopg.connect(admin, autocommit=True, connect_timeout=10) as c:
                c.execute(f'drop database if exists "{self.name}" with (force)')
        except Exception:  # noqa: BLE001 -- one left behind is named for this run, and harmless
            pass


def fresh(path, label=None):
    """A database of this suite's own (see the module's docstring). `path` is
    where its sqlite file goes when it is one; `label` names the PostgreSQL
    database (default: the suite's own file name)."""
    if label is None:
        import __main__
        label = os.path.splitext(os.path.basename(getattr(__main__, "__file__", "suite")))[0].replace("verify_", "")
    return Own(path, label)
