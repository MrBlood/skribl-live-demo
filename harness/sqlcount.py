#!/usr/bin/env python3
"""The shared server, counting what it asks its database.

    python3 harness/sqlcount.py FILE --app app run --port 5001 --no-reload

Everything after FILE is Flask's own command line, run as `python3 -m flask`
runs it, with one thing done before the app loads: each statement SQLAlchemy
sends is one byte added to FILE. run_harness.sh starts its shared server this
way and reads FILE's size before and after each suite, so the table of
seconds at the end of a run also says how many statements each suite put to
the job's database.

WHY (Dec 23, docs/THREE-DAYS.md "Before the story"). CI ran every suite twice,
once on sqlite and once on PostgreSQL. Most of them draw in the editors and
never reach a table: the Pad's page, Flip's, a script, a stylesheet ask the
database nothing, so their second run was the first one again, and could
never tell the two databases apart. The count says which those are, measured
rather than guessed; harness/shard.py keeps the list (SAME_ON_BOTH) and a
check that a listed suite still asks nothing.

It counts the SHARED server alone. A suite that boots a server of its own
asks through harness/owndb.py, which gives it the job's engine.
"""
import os
import sys


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    fd = os.open(sys.argv[1], os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    from sqlalchemy import event
    from sqlalchemy.engine import Engine

    @event.listens_for(Engine, "before_cursor_execute")
    def _count(conn, cursor, statement, parameters, context, executemany):
        os.write(fd, b".")

    # As `python3 -m flask ...` from the same folder: Flask's command line,
    # and nothing of the harness's own on the import path (a script's folder
    # goes there first, and a suite helper's name must never shadow a module
    # the app imports).
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.getcwd()) != here]
    sys.path.insert(0, os.getcwd())
    sys.argv = ["flask"] + sys.argv[2:]
    from flask.cli import main as flask_main
    flask_main()


if __name__ == "__main__":
    main()
