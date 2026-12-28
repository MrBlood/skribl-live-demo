"""A VERSION PUT BACK OVER A NEWER DATABASE STARTS (Dec 27).

A start brings the tables up first (`python -m alembic upgrade head && gunicorn
app:app`, Render's own setting). Put back, a version finds a database that a
newer one has brought further, at a revision it has never heard of, and Alembic
stops there: "Can't locate revision identified by ...". So what is meant to
undo a bad day could not start at all, though /healthz was written to welcome
it (app.py _health, social.ready: "a rollback's"). Rehearsed, never met
(harness/tools/rehearse.py, "PUT BACK").

There is nothing to bring up then: every table this code knows is there, and
what the newer version added is what it does not look at. It is what the
version before does in every deploy already, serving on over tables its
successor has just brought up, until the traffic is handed over.

Only for that one ask (`upgrade head`). Taking a step back, or stamping, from a
revision this code does not know still stops, and says so.

THE SITE'S OWN CHAIN NEEDS NONE OF THIS: it has never stopped a start
(gunicorn.conf.py: what it cannot do is logged, and the site is served on).
"""
from alembic.runtime.migration import MigrationContext


def newer(context, connection):
    """Whether this is `alembic upgrade head` over a database already past what
    this code knows; said, for the deploy's log. Asked before Alembic is handed
    the connection, which goes to it with nothing begun."""
    asked = context.config.cmd_opts      # (None where Alembic is asked in Python: a harness, never a start)
    if not asked or asked.cmd[0].__name__ != "upgrade" or asked.revision not in ("head", "heads"):
        return False
    at = MigrationContext.configure(connection).get_current_heads()
    connection.commit()
    known = {r.revision for r in context.script.walk_revisions()} if at else ()
    ahead = [r for r in at if r not in known]
    if ahead:
        print(f"[env.py] this database is at {', '.join(ahead)}, which a newer version brought it to and this one does not "
              "know: nothing to bring up, starting over it as it is.", flush=True)
    return bool(ahead)
