"""The Alembic migration chain.

Skribl created its schema with `db.create_all()`, which is fine for a demo and
unusable for a platform: it cannot alter an existing table, so every schema
change would mean losing the data. A host also cannot let a component's
migrations touch its own tables.

Self-contained: builds throwaway SQLite databases in a temp directory and never
touches the harness server or its database, so it can run alongside everything
else. PostgreSQL behaviour is covered by running the same chain in CI's postgres
job.

The assertions that matter:
  * The chain applies cleanly to an EMPTY database.
  * The chain applies cleanly to a POPULATED v131 database — the real case, and
    the one that fails if a NOT NULL column is added without a server default.
  * Existing rows are backfilled as 'unlisted', not 'public'. Getting this
    backwards would retroactively publish every Skribl ever made into the feed.
  * Migrations are scoped to Skribl: a host table in the same database is left
    strictly alone, and autogenerate does not propose dropping it.
  * The chain's end state matches the models, so nobody has to remember to write
    a migration after editing a column.
"""
import os
import re
import shutil
import subprocess
import sys
import json
import sqlite3
import tempfile
from datetime import datetime
from pathlib import Path
from assertions import make_check

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

results = []
check = make_check(results, sep="→")


def alembic(db_path, *args):
    env = dict(os.environ, DATABASE_URL=f"sqlite:///{db_path}")
    return subprocess.run([sys.executable, "-m", "alembic", *args],
                          cwd=ROOT, env=env, capture_output=True, text=True)


if shutil.which("alembic") is None and \
        subprocess.run([sys.executable, "-c", "import alembic"],
                       capture_output=True).returncode != 0:
    print("SUITE-SKIPPED: alembic is not installed.")
    raise SystemExit(77)

tmp = tempfile.mkdtemp()
BASELINE = "6aa1de24dda3"

print("\nMIGRATIONS — the chain applies to an empty database")
db1 = os.path.join(tmp, "empty.db")
r = alembic(db1, "upgrade", "head")
check("upgrade head succeeds on a fresh database", r.returncode == 0,
      (r.stderr or "").strip().splitlines()[-1:] and (r.stderr).strip().splitlines()[-1] or "")
cols = {c[1] for c in sqlite3.connect(db1).execute("pragma table_info(skribl_posts)")}
check("skribl_posts exists with the expected columns",
      {"id", "public_id", "user_id", "title", "caption", "payload_json",
       "has_audio", "created_at", "visibility"} <= cols, str(sorted(cols)))
idx = {r[1] for r in sqlite3.connect(db1).execute("pragma index_list(skribl_posts)")}
check("the feed indexes exist",
      {"ix_skribl_posts_user_created", "ix_skribl_posts_visibility_created"} <= idx,
      str(sorted(idx)))

print("\nMIGRATIONS — the chain applies to a POPULATED v131 database")
db2 = os.path.join(tmp, "legacy.db")
r = alembic(db2, "upgrade", BASELINE)
check("a database can be brought to the v131 baseline", r.returncode == 0)
con = sqlite3.connect(db2)
con.execute("insert into skribl_posts (public_id,user_id,title,payload_json,has_audio,created_at)"
            " values ('legacy1',1,'old post','{}',0,?)", (datetime.now().isoformat(),))
con.commit()
pre_cols = {c[1] for c in con.execute("pragma table_info(skribl_posts)")}
check("the v131 baseline has NO visibility column (it describes v131, not today)",
      "visibility" not in pre_cols,
      "the baseline folded v132 in — an existing deploy could not be stamped at it")

r = alembic(db2, "upgrade", "head")
check("upgrading a table that already has rows succeeds", r.returncode == 0,
      "a NOT NULL column with no server_default fails exactly here")
rows = list(sqlite3.connect(db2).execute("select public_id, visibility from skribl_posts"))
check("the pre-existing row survived the migration", len(rows) == 1, str(rows))
check("and it was backfilled as 'unlisted', NOT 'public'",
      rows and rows[0][1] == "unlisted",
      f"got {rows[0][1]!r} — 'public' would publish every legacy Skribl to the feed")

print("\nMIGRATIONS — pre-v135 local media is adopted, not orphaned")
# The legacy row above uses payload_json='{}', which is why this gap existed:
# the suite proved a populated table upgrades, but never a populated table
# holding MEDIA. SKRIBL_MEDIA_BACKEND=local has been supported since v132, so a
# real database can hold posts referencing /media/<key> objects. v135 authorises
# those objects through skribl_post_media and treats an object with no rows as
# orphaned — so without a data backfill, upgrading 404s the audio and images of
# every previously posted Skribl.
db5 = os.path.join(tmp, "legacymedia.db")
r = alembic(db5, "upgrade", "88f18e7f844d")
check("a database can be brought to the pre-v135 revision", r.returncode == 0)
_K1, _K2 = "a" * 64 + ".wav", "b" * 64 + ".png"
_con = sqlite3.connect(db5)
_payload = json.dumps({"frames": [{"music": {"data": f"/media/{_K1}"},
                                   "photo": {"data": f"/media/{_K2}"}}]})
_con.execute("insert into skribl_posts (public_id,user_id,title,payload_json,"
             "has_audio,created_at,visibility) values"
             " ('legacy-media',1,'pre-v135 media',?,1,?,'public')",
             (_payload, datetime.now().isoformat()))
_con.execute("insert into skribl_posts (public_id,user_id,title,payload_json,"
             "has_audio,created_at,visibility) values"
             " ('no-media',1,'none','{}',0,?,'public')",
             (datetime.now().isoformat(),))
_con.commit()
check("the pre-v135 revision has no association table yet",
      not list(_con.execute("select name from sqlite_master where"
                            " name='skribl_post_media'")))

r = alembic(db5, "upgrade", "head")
check("upgrading a database that already holds local media succeeds",
      r.returncode == 0, (r.stderr or "").strip().splitlines()[-1:] and
      (r.stderr).strip().splitlines()[-1] or "")
_con = sqlite3.connect(db5)
_assoc = list(_con.execute(
    "select p.public_id, m.media_key from skribl_post_media m"
    " join skribl_posts p on p.id = m.post_id order by m.media_key"))
check("both referenced objects were adopted", len(_assoc) == 2,
      f"{len(_assoc)} rows — pre-v135 media would 404 as orphaned")
check("they are attached to the post that actually referenced them",
      all(pid == "legacy-media" for pid, _ in _assoc), str(_assoc))
check("the exact keys were extracted, not a mangled substring",
      {k for _, k in _assoc} == {_K1, _K2},
      str(sorted(k[:10] for _, k in _assoc)))
check("a post with no media gains no association rows",
      not list(_con.execute(
          "select 1 from skribl_post_media m join skribl_posts p"
          " on p.id = m.post_id where p.public_id = 'no-media'")))

print("\nMIGRATIONS — a database already stamped at v135 still gets the backfill")
# The previous suite started at the PRE-v135 revision and upgraded to head,
# proving v132->v136 and saying nothing about v135->v136. That mattered: the
# backfill was first added by EDITING the already-released v135 revision, so a
# database actually stamped at 86171614cb85 saw itself as current and never ran
# it. The fix that mattered ran only where the problem did not exist.
V135 = "86171614cb85"
db6 = os.path.join(tmp, "v135stamped.db")
r = alembic(db6, "upgrade", V135)
check("a database can be brought to the released v135 revision", r.returncode == 0)
_con = sqlite3.connect(db6)
check("v135 creates the association table but leaves it EMPTY",
      list(_con.execute("select name from sqlite_master where name='skribl_post_media'"))
      and not list(_con.execute("select 1 from skribl_post_media")))

_REAL = "a" * 64 + ".wav"
_VICTIM = "c" * 64 + ".png"
_now = datetime.now().isoformat()
_con.execute("insert into skribl_posts (public_id,user_id,title,payload_json,"
             "has_audio,created_at,visibility) values"
             " ('realmedia',1,'real',?,1,?,'public')",
             (json.dumps({"frames": [{"music": {"data": f"/media/{_REAL}"}}]}), _now))
# A post that merely NAMES someone else's key in fields the API preserves.
_con.execute("insert into skribl_posts (public_id,user_id,title,payload_json,"
             "has_audio,created_at,visibility) values"
             " ('forger',2,'forger',?,0,?,'public')",
             (json.dumps({"notes": f"see /media/{_VICTIM}",
                          "stolen": f"/media/{_VICTIM}",
                          "frames": []}), _now))
# A NARROWER forgery: a per-frame "thumbnail". The application's walker has no
# such slot — captureCurrentFrame() never writes one and the share thumbnail is
# top-level only — but POST preserves unknown fields, so an attacker could
# persist it. A backfill that assumed the slot existed would promote it into a
# real association. Seeded here precisely because a draft of the migration did.
_con.execute("insert into skribl_posts (public_id,user_id,title,payload_json,"
             "has_audio,created_at,visibility) values"
             " ('frameforger',3,'frame forger',?,0,?,'public')",
             (json.dumps({"frames": [{"thumbnail": f"/media/{_VICTIM}"}]}), _now))
# A PREFIXED deployment: the local store builds URLs with url_for, so a
# blueprint mounted at /skribl stores "/skribl/media/<key>". These must be
# adopted; the first backfill only matched a root-mounted path.
_PREFIXED = "d" * 64 + ".wav"
_con.execute("insert into skribl_posts (public_id,user_id,title,payload_json,"
             "has_audio,created_at,visibility) values"
             " ('prefixed',4,'mounted at /skribl',?,1,?,'public')",
             (json.dumps({"frames": [{"music": {"data": f"/skribl/media/{_PREFIXED}"}}]}),
              _now))
_con.commit()

r = alembic(db6, "upgrade", "head")
check("upgrading FROM v135 runs a further revision", r.returncode == 0
      and "Running upgrade" in (r.stdout + r.stderr),
      "no revision after v135 — editing the released one would look like this")
_con = sqlite3.connect(db6)
_rows = list(_con.execute(
    "select p.public_id, m.media_key from skribl_post_media m"
    " join skribl_posts p on p.id = m.post_id"))
check("the genuine media reference was adopted",
      any(pid == "realmedia" and k == _REAL for pid, k in _rows), str(_rows))
check("the FORGER gained nothing by naming another post's key",
      not any(pid == "forger" for pid, _ in _rows),
      "a text scan of payload_json would have granted it — that is the v135 "
      "forgery, recreated in a migration")

r = alembic(db6, "upgrade", "head")
check("a per-frame 'thumbnail' grants NO association",
      not any(pid == "frameforger" for pid, _ in _rows),
      "the walker has no frames[i].thumbnail slot — inventing one is a hole")
check("a PREFIXED media URL is adopted (/skribl/media/<key>)",
      any(pid == "prefixed" and k == _PREFIXED for pid, k in _rows),
      "a deployment mounted under url_prefix would keep 404ing its own media")

check("re-running the backfill is idempotent", r.returncode == 0)
_after = len(list(sqlite3.connect(db6).execute("select 1 from skribl_post_media")))
check("and does not duplicate associations", _after == len(_rows),
      f"{_after} rows vs {len(_rows)}")

print("\nMIGRATIONS — the downgrade to Integer refuses rather than reassigning")
# THE FINDING, from an adversarial audit of v279: the non-numeric refusal was
# written as PostgreSQL's `!~` and placed AFTER the SQLite branch returned, so
# SQLite never got it while the docstring called the guarantee universal.
#
# WHAT THAT COSTS IS WORSE THAN THE AUDIT SAID, and it is measured here rather
# than reasoned about. SQLite's rebuild does not leave a non-numeric id alone;
# it converts, taking whatever numeric prefix it finds and 0 when there is
# none. The fixture below is the real shapes a host uses.
import importlib.util as _ilu
import sqlalchemy as sa
from alembic.migration import MigrationContext
from alembic.operations import Operations
_mig_path = (ROOT / "skribl" / "migrations" / "versions"
             / "b7d240ac91e3_v279_user_id_to_text.py")
_spec = _ilu.spec_from_file_location("_v279_text", _mig_path)
_v279 = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_v279)

_IDS = ["3f2a-9c11-uuid", "abc-def", "01ARZ3NDEKTSV4", "auth0|60f1",
        "a@b.com", "42"]


def _seeded_sqlite():
    eng = sa.create_engine("sqlite://")
    with eng.begin() as c:
        c.exec_driver_sql("CREATE TABLE skribl_posts "
                          "(id INTEGER PRIMARY KEY, user_id VARCHAR(255))")
        for v in _IDS:
            c.exec_driver_sql("INSERT INTO skribl_posts (user_id) VALUES (?)", (v,))
    return eng


def _run_downgrade(eng):
    """Call the migration's real downgrade() under a live Alembic op context.

    NOT `_refuse_non_numeric(conn)`. Calling the helper proves the helper
    works and says nothing about whether downgrade() reaches it -- and the
    v279 defect was PLACEMENT, not the check: the guard existed and sat after
    the SQLite branch returned. A test that calls the helper stays green
    through the exact bug it was written for. (Confirmed by mutation: moving
    the call back below the branch left the first version of this section
    passing.)
    """
    with eng.begin() as conn:
        ctx = MigrationContext.configure(conn)
        with Operations.context(ctx):
            _v279.downgrade()


# 1. The guard refuses, on SQLite, which is the finding.
_eng = _seeded_sqlite()
_refused, _msg = False, ""
try:
    _run_downgrade(_eng)
except RuntimeError as _exc:
    _refused, _msg = True, str(_exc)
check("SQLite: the downgrade guard refuses a non-numeric user_id", _refused,
      "the v279 guard returned before this check on SQLite, and the docstring "
      "called the refusal universal")
# The examples are the first three SORTED, so naming one literally here would
# be asserting the sort order by accident — which is how the first version of
# this line failed, on 'abc-def' sorting fourth.
check("...and the refusal names how many and shows examples",
      "5 distinct" in _msg and sum(v in _msg for v in _IDS) >= 3, _msg[:140])

# 2. It does NOT refuse a table that is genuinely all-numeric. A guard that
#    refuses everything protects nothing and would be indistinguishable here.
_eng2 = sa.create_engine("sqlite://")
with _eng2.begin() as c:
    c.exec_driver_sql("CREATE TABLE skribl_posts "
                      "(id INTEGER PRIMARY KEY, user_id VARCHAR(255))")
    for v in ("1", "42", "999"):
        c.exec_driver_sql("INSERT INTO skribl_posts (user_id) VALUES (?)", (v,))
    c.exec_driver_sql("INSERT INTO skribl_posts (user_id) VALUES (NULL)")
_ok = True
try:
    _run_downgrade(_eng2)
except RuntimeError:
    _ok = False
check("...and allows an all-numeric table through, NULLs included", _ok,
      "an integer host must still be able to roll back")

# 3. WHAT THE GUARD PREVENTS, run for real so the severity is a measurement.
#    Without it, these are the owners the posts end up with.
_eng3 = _seeded_sqlite()
with _eng3.begin() as _conn:
    _op = Operations(MigrationContext.configure(_conn))
    with _op.batch_alter_table("skribl_posts") as _b:
        _b.alter_column("user_id", existing_type=sa.String(255),
                        type_=sa.Integer(), existing_nullable=True)
with _eng3.connect() as _c:
    _after = [r[0] for r in _c.exec_driver_sql(
        "SELECT user_id FROM skribl_posts ORDER BY id")]
_mangled = [(b, a) for b, a in zip(_IDS, _after) if str(a) != b]
check("UNGUARDED, the SQLite rebuild silently rewrites authorship",
      len(_mangled) == 5,
      f"{len(_mangled)} of {len(_IDS)} changed — if this drops to 0 the guard "
      "is protecting against nothing and the refusal should go")
# The collision is the part that makes it a security bug rather than data loss.
_zeros = [b for b, a in zip(_IDS, _after) if a == 0]
check("...and collapses distinct owners onto a single id", len(_zeros) >= 2,
      f"{_zeros} all became user 0 — each could then delete the others' posts")

print("\nMIGRATIONS — released revisions are immutable")
# The guard for the mistake this project made twice. Editing a released revision
# is invisible to Alembic: a database stamped at it sees current == head and runs
# nothing, so the fix reaches only the databases that never needed it.
import ast
import hashlib
_released = ROOT / "skribl" / "migrations" / "RELEASED.txt"
check("the released-revision manifest exists", _released.is_file())
if _released.is_file():
    _frozen, _frozen_up = {}, {}
    for _line in _released.read_text(encoding="utf-8").splitlines():
        if _line.startswith("#") or not _line.strip():
            continue
        if _line.startswith("upgrade "):
            _, _d, _rev = _line.split()
            _frozen_up[_rev] = _d
            continue
        _d, _rev = _line.split()
        _frozen[_rev] = _d
    _changed, _unlisted = [], []
    for _f in sorted((ROOT / "skribl" / "migrations" / "versions").glob("*.py")):
        _rev = _f.name.split("_")[0]
        _actual = hashlib.sha256(_f.read_bytes()).hexdigest()
        if _rev not in _frozen:
            _unlisted.append(_rev)
        elif _frozen[_rev] != _actual:
            _changed.append(_rev)
    # THE HALF THAT CAN NEVER CHANGE, pinned separately since v280. The file
    # digest answers "did anything move?"; this answers "did the part that has
    # ALREADY RUN on real databases move?" -- and only the second is what the
    # immutability rule is really protecting. An upgrade() edit reaches no
    # stamped database, so it is always a mistake. A downgrade() edit reaches
    # every one of them, so it is sometimes the only possible fix, and v280's
    # b7d240ac91e3 amendment is one; see the note in RELEASED.txt.
    #
    # Normalised through ast.unparse so reflowing a docstring or a comment
    # cannot trip it, and so a real change to the statements cannot hide behind
    # reformatting.
    _up_changed, _up_missing = [], []
    for _f in sorted((ROOT / "skribl" / "migrations" / "versions").glob("*.py")):
        _rev = _f.name.split("_")[0]
        _tree = ast.parse(_f.read_text(encoding="utf-8"))
        _up = next((n for n in _tree.body
                    if isinstance(n, ast.FunctionDef) and n.name == "upgrade"), None)
        if _up is None:
            continue
        _actual_up = hashlib.sha256(ast.unparse(_up).encode()).hexdigest()
        if _rev not in _frozen_up:
            _up_missing.append(_rev)
        elif _frozen_up[_rev] != _actual_up:
            _up_changed.append(_rev)
    check("no released migration's UPGRADE path has been edited", not _up_changed,
          ", ".join(_up_changed) + " — this is the edit that reaches no database "
          "that needs it; add a revision instead")
    check("every released migration has a pinned upgrade path", not _up_missing,
          ", ".join(_up_missing) + " — append its `upgrade <sha>  <rev>` line to "
          "RELEASED.txt; an unpinned upgrade path is an unguarded one")
    check("no released migration has been edited", not _changed,
          f"{_changed} — add a revision instead; editing one is a silent no-op "
          f"for every database already stamped at it")
    check("every revision on disk is listed as released", not _unlisted,
          f"{_unlisted} — append its digest to RELEASED.txt")

print("\nMIGRATIONS — a database at the RELEASED v137 head is repaired")
# The upgrade the previous suite could not see. It started at v135 and ran to
# head, which proves v135->current and says nothing about v137->v138 — and
# v137->v138 is exactly where "edited in place" shows up as zero revisions run.
V137 = "e4b7c9a15d2f"
db7 = os.path.join(tmp, "v137head.db")
r = alembic(db7, "upgrade", "86171614cb85")
check("a database can be brought to the pre-v137 revision", r.returncode == 0)
_PREF = "d" * 64 + ".wav"
_VIC = "c" * 64 + ".png"
_GOOD = "a" * 64 + ".wav"
_con = sqlite3.connect(db7)
_now2 = datetime.now().isoformat()
for _pid, _uid, _payload in [
        ("prefixed", 4, {"frames": [{"music": {"data": f"/skribl/media/{_PREF}"}}]}),
        ("frameforger", 3, {"frames": [{"thumbnail": f"/media/{_VIC}"}]}),
        ("realmedia", 1, {"frames": [{"music": {"data": f"/media/{_GOOD}"}}]})]:
    _con.execute("insert into skribl_posts (public_id,user_id,title,payload_json,"
                 "has_audio,created_at,visibility) values (?,?,?,?,0,?,'public')",
                 (_pid, _uid, _pid, json.dumps(_payload), _now2))
_con.commit()

r = alembic(db7, "upgrade", V137)
check("the released v137 migration runs", r.returncode == 0)
_before = {(a, b) for a, b in sqlite3.connect(db7).execute(
    "select p.public_id, m.media_key from skribl_post_media m"
    " join skribl_posts p on p.id = m.post_id")}
check("v137 left the prefixed deployment with NO association",
      not any(a == "prefixed" for a, _ in _before),
      "if this passes, the bug being repaired is reproduced")
check("and invented one for the per-frame thumbnail",
      any(a == "frameforger" for a, _ in _before),
      "the false row this revision must clean up")

r = alembic(db7, "upgrade", "head")
check("upgrading FROM the released v137 head runs a NEW revision",
      r.returncode == 0 and "Running upgrade" in (r.stdout + r.stderr),
      "zero revisions ran — a released migration was edited in place again")
_after = {(a, b) for a, b in sqlite3.connect(db7).execute(
    "select p.public_id, m.media_key from skribl_post_media m"
    " join skribl_posts p on p.id = m.post_id")}
check("the prefixed deployment's media is adopted",
      any(a == "prefixed" and k == _PREF for a, k in _after), str(sorted(_after)))
check("the false per-frame-thumbnail association is REMOVED",
      not any(a == "frameforger" for a, _ in _after),
      "correcting the code does not delete rows the old code already wrote")
check("the genuine association is preserved",
      any(a == "realmedia" and k == _GOOD for a, k in _after))

r = alembic(db7, "upgrade", "head")
_again = len(list(sqlite3.connect(db7).execute("select 1 from skribl_post_media")))
check("the repair is idempotent", r.returncode == 0 and _again == len(_after),
      f"{_again} vs {len(_after)}")

print("\nMIGRATIONS — the repair never deletes a valid association")
# The v139 repair decided legitimacy by reverse-parsing the stored URL, so any
# presentation form its pattern did not recognise — a presigned S3 URL, a mount
# prefix containing characters outside [A-Za-z0-9._~%-] — computed as "not a
# legitimate reference" and the valid association was DELETED. With the local
# backend that turns working media into a 404. Storage returns the key precisely
# so nothing has to parse one back out of a URL; the cleanup parsed one anyway.
db8 = os.path.join(tmp, "urlforms.db")
r = alembic(db8, "upgrade", "86171614cb85")
check("a database can be brought to the pre-v137 revision", r.returncode == 0)
_S3 = "e" * 64 + ".wav"
_TEN = "f" * 64 + ".wav"
_VIC2 = "c" * 64 + ".png"
_OK = "a" * 64 + ".wav"
_con = sqlite3.connect(db8)
_n = datetime.now().isoformat()
for _pid, _payload in [
        # legitimate media, presented as a presigned S3 URL
        ("s3post", {"frames": [{"music": {"data": f"https://bucket/objects/{_S3}?X-Amz-Signature=abc"},
                                "thumbnail": f"/media/{_S3}"}]}),
        # legitimate media behind a prefix with a '+' in it
        ("tenant", {"frames": [{"music": {"data": f"/tenant+blue/media/{_TEN}"},
                                "thumbnail": f"/media/{_TEN}"}]}),
        # a genuine forgery: the key appears ONLY in the invalid slot
        ("frameforger2", {"frames": [{"thumbnail": f"/media/{_VIC2}"}]}),
        ("plain", {"frames": [{"music": {"data": f"/media/{_OK}"}}]})]:
    _con.execute("insert into skribl_posts (public_id,user_id,title,payload_json,"
                 "has_audio,created_at,visibility) values (?,1,?,?,0,?,'public')",
                 (_pid, _pid, json.dumps(_payload), _n))
_con.commit()
for _pid, _k in (("s3post", _S3), ("tenant", _TEN)):
    _rid = _con.execute("select id from skribl_posts where public_id=?", (_pid,)).fetchone()[0]
    _con.execute("insert into skribl_post_media (post_id,media_key) values (?,?)", (_rid, _k))
_con.commit()

r = alembic(db8, "upgrade", "head")
check("the full chain applies to a database with varied URL forms",
      r.returncode == 0, (r.stderr or "").strip().splitlines()[-1:] and
      (r.stderr).strip().splitlines()[-1] or "")
_final = {(a, b) for a, b in sqlite3.connect(db8).execute(
    "select p.public_id, m.media_key from skribl_post_media m"
    " join skribl_posts p on p.id = m.post_id")}
check("a presigned S3 URL keeps its association",
      ("s3post", _S3) in _final,
      "deleted — legitimacy was inferred from the presentation URL")
check("a custom mount prefix keeps its association",
      ("tenant", _TEN) in _final, str(sorted(a for a, _ in _final)))
check("a plain /media/<key> reference is unaffected", ("plain", _OK) in _final)
check("and the genuine forgery is still NOT granted one",
      not any(a == "frameforger2" for a, _ in _final),
      "preserving valid rows must not resurrect invalid ones")

print("\nMIGRATIONS — the repair's batch size cannot change its result")
# f0a3d81b47e2 was edited after release to reduce BATCH from 500 to 25 (each row
# carries a payload of up to MAX_CONTENT_LENGTH, so 500 rows is up to 12.5 GB at
# once). Editing a released migration is otherwise forbidden here; the
# justification is that batch size affects only how much is held in memory,
# never which rows result. That justification is ASSERTED nowhere and PROVED
# here: same fixture, several batch sizes, identical output.
_mig = next((ROOT / "skribl" / "migrations" / "versions").glob("f0a3d81b47e2_*.py"), None)
check("the repair revision is present", _mig is not None)
if _mig:
    _src = _mig.read_text(encoding="utf-8")
    _declared = re.search(r"^BATCH = (\d+)", _src, re.M)
    check("the batch size is small enough to bound memory",
          _declared and int(_declared.group(1)) <= 50,
          f"BATCH={_declared.group(1) if _declared else '?'} — each row carries a "
          f"payload of up to MAX_CONTENT_LENGTH")

    _outputs = []
    for _b in (1, 7, 50):
        _db = os.path.join(tmp, f"batch{_b}.db")
        alembic(_db, "upgrade", "86171614cb85")
        _c = sqlite3.connect(_db)
        _t = datetime.now().isoformat()
        for _i in range(9):
            _k = format(_i, "x") + "0" * 63 + ".wav"
            _c.execute("insert into skribl_posts (public_id,user_id,title,"
                       "payload_json,has_audio,created_at,visibility) values"
                       " (?,1,?,?,0,?,'public')",
                       (f"b{_b}p{_i}", f"p{_i}",
                        json.dumps({"frames": [{"music": {"data": f"/media/{_k}"}}]}), _t))
        _c.commit()
        _patched = _src.replace(f"BATCH = {_declared.group(1)}", f"BATCH = {_b}", 1)
        _mig.write_text(_patched, encoding="utf-8")
        try:
            alembic(_db, "upgrade", "head")
        finally:
            _mig.write_text(_src, encoding="utf-8")
        _outputs.append(sorted(
            k for _, k in sqlite3.connect(_db).execute(
                "select post_id, media_key from skribl_post_media")))
    check("batch sizes 1, 7 and 50 produce identical associations",
          len({tuple(o) for o in _outputs}) == 1,
          f"row counts {[len(o) for o in _outputs]}")
    check("and the migration file was restored after the probe",
          _mig.read_text(encoding="utf-8") == _src)

print("\nMIGRATIONS — scoped to Skribl, never the host's tables")
db3 = os.path.join(tmp, "shared.db")
con = sqlite3.connect(db3)
con.execute("create table host_users (id integer primary key, email text)")
con.execute("insert into host_users (email) values ('someone@example.com')")
con.commit()
r = alembic(db3, "upgrade", "head")
check("Skribl's chain applies to a database it shares with a host",
      r.returncode == 0)
con = sqlite3.connect(db3)
survived = list(con.execute("select email from host_users"))
check("the host's table is untouched", survived == [("someone@example.com",)],
      str(survived))
tables = {t[0] for t in con.execute("select name from sqlite_master where type='table'")}
check("both Skribl's tables and the host's coexist",
      {"host_users", "skribl_posts", "skribl_rate_events"} <= tables,
      str(sorted(tables)))

r = alembic(db3, "revision", "--autogenerate", "-m", "scope probe")
out = (r.stdout or "") + (r.stderr or "")
check("autogenerate does NOT propose dropping the host's table",
      "host_users" not in out,
      "include_object is not filtering — a host would lose its tables")
# Clean up the probe revision so it cannot be committed by accident.
for line in out.splitlines():
    if "Generating" in line and ".py" in line:
        probe = line.split("Generating")[1].split("...")[0].strip()
        try:
            os.remove(probe)
        except OSError:
            pass

print("\nMIGRATIONS — the chain matches the models")
db4 = os.path.join(tmp, "drift.db")
alembic(db4, "upgrade", "head")
r = alembic(db4, "revision", "--autogenerate", "-m", "drift probe")
out = (r.stdout or "") + (r.stderr or "")
drift = [l for l in out.splitlines()
         if "Detected" in l and "host_users" not in l]
check("no schema drift between the migrations and the models", not drift,
      "; ".join(d.split("]")[-1].strip() for d in drift[:3]))
for line in out.splitlines():
    if "Generating" in line and ".py" in line:
        probe = line.split("Generating")[1].split("...")[0].strip()
        try:
            os.remove(probe)
        except OSError:
            pass

shutil.rmtree(tmp, ignore_errors=True)

# ---- v180: the invariants are enforced by the database, not only by Python --
# The package expects a host application to touch the same database and
# possibly construct models itself, so an invariant that authorisation depends
# on must not live only in application code.
try:
    import sqlite3 as _sq
    import tempfile as _tf

    _d = _tf.mkdtemp(prefix="skribl-v180-")
    _db = os.path.join(_d, "inv.db")
    alembic(_db, "upgrade", "head")
    _c = _sq.connect(_db)
    _c.execute("PRAGMA foreign_keys = ON")

    _fks = _c.execute("PRAGMA foreign_key_list(skribl_post_media)").fetchall()
    check("skribl_post_media has a foreign key to skribl_posts",
          any(r[2] == "skribl_posts" and r[3] == "post_id" for r in _fks),
          f"got {_fks}")
    check("and it cascades, so a deleted post takes its associations with it",
          any((r[6] or "").upper() == "CASCADE" for r in _fks),
          "otherwise the orphan sweep sees their media as still referenced")

    _c.execute("INSERT INTO skribl_posts "
               "(public_id, title, payload_json, has_audio, created_at, visibility) "
               "VALUES ('inv-1', 'inv', '{}', 0, '2026-01-01 00:00:00', 'public')")
    _pid = _c.execute("SELECT id FROM skribl_posts WHERE public_id='inv-1'").fetchone()[0]
    _c.execute("INSERT INTO skribl_post_media (post_id, media_key) VALUES (?, 'abc.png')",
               (_pid,))
    _c.commit()
    _refused = False
    try:
        _c.execute("INSERT INTO skribl_post_media (post_id, media_key) "
                   "VALUES (999999, 'ghost.png')")
        _c.commit()
    except Exception:       # noqa: BLE001
        _refused = True
        _c.rollback()
    check("an association for a post that does not exist is refused",
          _refused, "authorisation by a row nothing points at is not "
                    "authorisation")

    _c.execute("DELETE FROM skribl_posts WHERE id = ?", (_pid,))
    _c.commit()
    _left = _c.execute("SELECT COUNT(*) FROM skribl_post_media WHERE post_id = ?",
                       (_pid,)).fetchone()[0]
    check("deleting a post removes its associations", _left == 0, f"{_left} left")

    _bad = False
    try:
        _c.execute("INSERT INTO skribl_rate_events (bucket, key_hash, created_at, state) "
                   "VALUES ('posts', 'x', '2026-01-01', 'weird')")
        _c.commit()
    except Exception:       # noqa: BLE001
        _bad = True
        _c.rollback()
    check("a rate-event state outside pending/committed is refused",
          _bad, "a third value counts as neither and holds no quota slot")
    _c.close()
except Exception as _e5:    # noqa: BLE001
    check("the v180 invariants are testable", False, repr(_e5))

# ── the deploy actually APPLIES the chain (v267) ─────────────────────────────
# A migration chain that never runs is decoration. Production drifted a whole
# release behind head and the missing skribl_pending_media table 500'd every
# media-carrying post, because `db.create_all()` lives only in the init-db CLI
# and the deploy start command was a bare `gunicorn app:app` with no migration
# step. The fix is one line in the Procfile: run `alembic upgrade head` before
# serving, so every deploy converges the schema to head. These assertions pin
# that wiring so it cannot silently regress to bare gunicorn again.
try:
    _procfile = (ROOT / "Procfile").read_text()
    _web = next((ln for ln in _procfile.splitlines()
                 if ln.strip().startswith("web:")), "")
    check("the Procfile's web process runs `alembic upgrade head`",
          "alembic upgrade head" in _web, _web.strip() or "(no web: line)")
    check("it still starts gunicorn to serve", "gunicorn" in _web,
          _web.strip())
    # Order matters: the schema must be at head BEFORE the app accepts a request,
    # so the migrate has to come first and gate the server on its success.
    _mig_at = _web.find("alembic upgrade head")
    _gun_at = _web.find("gunicorn")
    check("the migration runs BEFORE the server starts",
          _mig_at != -1 and _gun_at != -1 and _mig_at < _gun_at,
          f"migrate@{_mig_at} gunicorn@{_gun_at}")
    check("the server is gated on the migration succeeding (chained with &&)",
          "&&" in _web and _web.find("&&") > _mig_at and _web.find("&&") < _gun_at,
          "a bad schema must fail the deploy, not serve on it")
except Exception as _e6:    # noqa: BLE001
    check("the deploy's migration wiring is inspectable", False, repr(_e6))

print("\nMIGRATIONS \u2014 v309 adds columns and nothing else; the backfill is a command")
# THE MIGRATION MUST NOT BE ABLE TO TAKE THE SITE DOWN, which is a claim about
# what is NOT in it. `Procfile` is `alembic upgrade head && gunicorn app:app`,
# so anything in upgrade() gates the server -- and this revision's backfill
# exited the deploy twice in one afternoon, once on a cast that ran before its
# guard and once with the backend dropping the connection mid-statement.
#
# ASSERTED ON THE PARSED FUNCTION, not on a substring of the file: the docstring
# explaining all of this necessarily contains the words the naive check would
# look for, which is the "match the mechanism, not the word" failure this tree
# has hit in four files now.
_v309_path = (ROOT / "skribl" / "migrations" / "versions"
              / "b5c1e7d92a34_v309_post_canvas_size.py")
_v309_tree = ast.parse(_v309_path.read_text(encoding="utf-8"))
_v309_up = next((n for n in _v309_tree.body
                 if isinstance(n, ast.FunctionDef) and n.name == "upgrade"), None)
_calls9 = [n.func.attr for n in ast.walk(_v309_up)
           if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)] \
    if _v309_up else []
# `Column` and `Integer` are sa.Column(...)/sa.Integer() inside the two
# add_column calls -- the schema being described, not work being done.
check("v309's upgrade() only adds columns \u2014 it runs no data statement",
      _v309_up is not None
      and set(_calls9) <= {"add_column", "Column", "Integer"}
      and _calls9.count("add_column") == 2,
      f"calls: {_calls9} \u2014 a backfill here gates gunicorn, and this one took "
      f"the site down twice before it moved out")
check("...and it reads no payload: no execute, no get_bind, no dialect branch",
      _v309_up is not None
      and not {"execute", "get_bind"} & set(_calls9),
      f"calls: {_calls9} \u2014 every JSON operator on a json column detoasts the "
      f"whole document, which is what dropped the connection")

sys.path.insert(0, str(ROOT))
from skribl.validation import _payload_canvas as _pycanvas        # noqa: E402
from skribl import backfill_canvas as _bf                        # noqa: E402

print("\nMIGRATIONS \u2014 the backfill command answers what the app's Python answers")
# TWO SPELLINGS OF ONE RULE, down from three. The command extracts `canvasSize`
# in SQL -- one parse per row, and only the small object crosses the wire --
# and then decides with validation._payload_canvas itself, so the rule cannot
# drift the way a hand-written SQL copy of it did.
#
# DRIVEN FOR REAL against a table seeded with the shapes a payload actually
# takes, INCLUDING unfillable ones in the middle and a fillable one after them.
# That ordering is not decoration: the first version of the loop paged on
# "canvas_w IS NULL" alone, could not step past a row it could not fill, and
# stopped early with the rest never looked at. A fixture of tidy payloads
# agrees with that bug.
_SHAPES = [
    ("a real drawing",            {"canvasSize": {"cssWidth": 816, "cssHeight": 612}}),
    ("no canvasSize at all",      {"frames": []}),
    ("canvasSize null",           {"canvasSize": None}),
    ("canvasSize not an object",  {"canvasSize": "816x612"}),
    ("canvasSize an array",       {"canvasSize": ["816", "612"]}),
    ("one edge only",             {"canvasSize": {"cssWidth": 816}}),
    ("a float edge",              {"canvasSize": {"cssWidth": 816.5, "cssHeight": 612}}),
    ("a zero edge",               {"canvasSize": {"cssWidth": 0, "cssHeight": 612}}),
    ("an edge past the cap",      {"canvasSize": {"cssWidth": 99999, "cssHeight": 612}}),
    ("a numeric STRING edge",     {"canvasSize": {"cssWidth": "816", "cssHeight": 612}}),
    ("a boolean edge",            {"canvasSize": {"cssWidth": True, "cssHeight": 612}}),
    ("an OBJECT where an edge goes",
                                  {"canvasSize": {"cssWidth": {"a": 1}, "cssHeight": 612}}),
    # AFTER that run of unfillable rows, and again last, because a loop that
    # cannot step past one would never reach either.
    ("a square one",              {"canvasSize": {"cssWidth": 707, "cssHeight": 707}}),
    ("a wide one",                {"canvasSize": {"cssWidth": 1024, "cssHeight": 576}}),
]

_eng9 = sa.create_engine("sqlite://")
with _eng9.begin() as c:
    c.exec_driver_sql("CREATE TABLE skribl_posts (id INTEGER PRIMARY KEY, "
                      "payload_json TEXT, canvas_w INTEGER, canvas_h INTEGER)")
    for _lbl, _pl in _SHAPES:
        c.exec_driver_sql("INSERT INTO skribl_posts (payload_json) VALUES (?)",
                          (json.dumps(_pl),))
    c.exec_driver_sql("INSERT INTO skribl_posts (payload_json) VALUES (?)",
                      ("not json {",))

import io as _io9                                                 # noqa: E402
from sqlalchemy.orm import Session as _Session9                   # noqa: E402
_sess9 = _Session9(_eng9)
# A batch SMALLER than the run of unfillable rows, so the paging is exercised
# rather than hidden by a batch that happens to span the whole table.
_seen9, _filled9, _failed9 = _bf.run(_sess9, batch=3, write=True, out=_io9.StringIO())
_got9 = [(r[0], r[1]) for r in _sess9.execute(
    sa.text("SELECT canvas_w, canvas_h FROM skribl_posts ORDER BY id")).fetchall()]

_want9 = [_pycanvas(pl) for _lbl, pl in _SHAPES] + [(None, None)]
_rows9 = [(lbl, w, g) for (lbl, _), w, g in
          zip(_SHAPES + [("not JSON at all", None)], _want9, _got9)]
_bad9 = [r for r in _rows9 if tuple(r[1]) != tuple(r[2])]
check("SQLite: the backfill agrees with _payload_canvas on every shape",
      not _bad9 and not _failed9,
      "; ".join(f"{lbl}: python {w} got {g}" for lbl, w, g in _bad9) or
      f"{len(_rows9)} shapes agree, {_failed9} failed batches")
check("...and it looked at EVERY row, not just up to the first it could not fill",
      _seen9 == len(_SHAPES) + 1,
      f"{_seen9} of {len(_SHAPES) + 1} \u2014 paging on `IS NULL` alone stops dead "
      f"at a row that has no size to write, and the rows after it never load")
check("...and the fillable rows AFTER that run were actually filled",
      _got9[-3] == (707, 707) and _got9[-2] == (1024, 576),
      f"{_got9[-3:]} \u2014 these sit behind four rows in a row that cannot be "
      f"filled, which is the arrangement the first loop could not get past")
check("...and no row carries one edge without the other",
      all((w is None) == (h is None) for w, h in _got9),
      f"{_got9} \u2014 a width with no height frames nothing and would make a "
      f"client invent the number it is missing")
# RE-RUNNING IS CHEAP AND CHANGES NOTHING. The command is the thing an operator
# runs by hand, possibly twice, possibly after an interruption.
_seen10, _filled10, _failed10 = _bf.run(_sess9, batch=3, write=True,
                                        out=_io9.StringIO())
check("...and a second run fills nothing and skips every row it already did",
      _filled10 == 0 and _failed10 == 0 and _seen10 < _seen9,
      f"second run looked at {_seen10} and filled {_filled10} \u2014 the work queue "
      f"is `canvas_w IS NULL`, so what is done stays done")

print("\nMIGRATIONS — after v330, the ground and the picture: columns only, and the backfill is a command")
# A host's tile lays the box around a drawing in its own ground, and a drawing
# made on a picture keeps that picture at its sides (the owner's "Yes to both,
# build them", Nov 14). describe_posts read both out of the payload on every
# page; they are columns now, written at post time, and a post from before
# them is read from its drawing until `python -m skribl.backfill_ground` fills
# it in. v309's lesson holds: the revision adds the columns and nothing else,
# asserted on its parsed upgrade(), and the data work is the command, driven
# here on SQLite against the payload shapes a gallery holds, hostile ones in
# a run with fillable ones behind them, and as a real command (a dry run, an
# interrupted run resumed, --limit, the exit codes). verify_postgres drives
# its PostgreSQL extraction against the same shapes.
_gp_path = (ROOT / "skribl" / "migrations" / "versions" / "d622ae38b444_after_v330_post_ground_and_photo.py")
_gp_up = next((n for n in ast.parse(_gp_path.read_text(encoding="utf-8")).body
               if isinstance(n, ast.FunctionDef) and n.name == "upgrade"), None)
_gp_calls = [n.func.attr for n in ast.walk(_gp_up)
             if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)] if _gp_up else []
_gp_added = [n.args[1].args[0].value for n in ast.walk(_gp_up) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
             and n.func.attr == "add_column" and len(n.args) == 2 and isinstance(n.args[1], ast.Call)
             and n.args[1].args and isinstance(n.args[1].args[0], ast.Constant)] if _gp_up else []
check("the ground's revision only adds its two columns, nullable — it runs no data statement and reads no payload",
      _gp_up is not None and set(_gp_calls) <= {"add_column", "Column", "String", "Boolean"}
      and sorted(_gp_added) == ["ground", "on_photo"] and not {"execute", "get_bind"} & set(_gp_calls)
      and all(any(k.arg == "nullable" and isinstance(k.value, ast.Constant) and k.value.value is True
                  for k in n.keywords) for n in ast.walk(_gp_up) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Attribute) and n.func.attr == "Column"),
      f"calls {_gp_calls}; columns {_gp_added} — anything more here gates gunicorn on every deploy")

from skribl import backfill_ground as _bg                          # noqa: E402
from skribl.validation import _payload_ground as _pyground, _payload_on_photo as _pyphoto  # noqa: E402

# Each shape, and the player's own answer for it (inlineplayer.js adopt():
# the first page's colour, else the payload's own; the first page's photo, and
# never the canvas a take began on, its base snapshot; framesOf's "a first
# page" only when `frames` is a list with something in it). A big picture,
# so a backfill that sent it would be seen sending it.
_PIC = "data:image/png;base64," + "A" * 120000
_GSHAPES = [
    ("a Pad drawing on the Pad's dark", {"frames": [{"background": {"color": "#0D0F14"}}]}, ("#0d0f14", False)),
    ("a page on a photo", {"frames": [{"background": {"color": "#fff"}, "photo": {"data": _PIC}}]}, ("#ffffff", True)),
    ("a page on the canvas it began on", {"frames": [{"baseSnapshot": _PIC}]}, ("", False)),
    ("the payload's own snapshot beside pages", {"frames": [{"background": {"color": "#123"}}], "baseSnapshot": _PIC},
     ("#112233", False)),
    ("from before pages, on a photo", {"background": {"color": "#ABC"}, "photo": {"data": _PIC}}, ("#aabbcc", True)),
    ("from before pages, plain", {"background": {"color": "#f6f2ea"}, "strokes": []}, ("#f6f2ea", False)),
    # A RUN OF HOSTILE ONES, longer than a batch.
    ("a photo on the second page alone", {"frames": [{"background": {"color": "#000000"}}, {"photo": {"data": _PIC}}]},
     ("#000000", False)),
    ("a top-level photo beside pages", {"frames": [{}], "photo": {"data": _PIC}}, ("", False)),
    ("no pages in the list, a top photo", {"frames": [], "photo": {"data": _PIC}, "background": {"color": "#010203"}},
     ("#010203", True)),
    ("pages an object", {"frames": {"0": {"photo": {"data": _PIC}}}, "background": {"color": "#0a0b0c"}},
     ("#0a0b0c", False)),
    ("a first page that is words", {"frames": ["a page"], "photo": {"data": _PIC}}, ("", False)),
    ("a first page that is null", {"frames": [None], "background": {"color": "#111"}}, ("#111111", False)),
    ("an empty photo", {"frames": [{"photo": {"data": ""}}]}, ("", False)),
    ("a photo that is words", {"frames": [{"photo": "data:image/png;base64,AAAA"}]}, ("", False)),
    ("a photo of 0", {"frames": [{"photo": {"data": 0}}]}, ("", False)),
    ("a photo of true", {"frames": [{"photo": {"data": True}}]}, ("", True)),
    ("an empty first-page colour", {"frames": [{"background": {"color": ""}}], "background": {"color": "#456"}},
     ("#445566", False)),
    ("a false first-page colour", {"frames": [{"background": {"color": False}}], "background": {"color": "#456"}},
     ("#445566", False)),
    ("a name for a colour", {"frames": [{"background": {"color": "red"}}], "background": {"color": "#456"}}, ("", False)),
    ("a long string for a colour", {"frames": [{"background": {"color": "#0d0f14; background: url(" + "x" * 200 + ")"}}]},
     ("", False)),
    ("a number for a colour", {"frames": [{"background": {"color": 7}}]}, ("", False)),
    ("an object for a colour", {"frames": [{"background": {"color": {"a": 1}}}], "background": {"color": "#456"}},
     ("", False)),
    ("a payload that is a list", [1, 2, 3], ("", False)),
    ("a payload that is words", "a string", ("", False)),
    # FILLABLE, AND BEHIND ALL OF THAT.
    ("a square one on a photo", {"frames": [{"background": {"color": "#fafafa"}, "photo": {"data": _PIC}}]},
     ("#fafafa", True)),
    ("a plain one, last", {"frames": [{"background": {"color": "#0d0f14"}}]}, ("#0d0f14", False)),
]
_GRAW = [("not JSON at all", "not json {", ("", False)), ("a NULL payload", None, ("", False))]
_eng_g = sa.create_engine("sqlite://")
with _eng_g.begin() as c:
    c.exec_driver_sql("CREATE TABLE skribl_posts (id INTEGER PRIMARY KEY, payload_json TEXT, ground VARCHAR(7), on_photo BOOLEAN)")
    for _lbl, _pl, _want in _GSHAPES:
        c.exec_driver_sql("INSERT INTO skribl_posts (payload_json) VALUES (?)", (json.dumps(_pl),))
    for _lbl, _raw, _want in _GRAW:
        c.exec_driver_sql("INSERT INTO skribl_posts (payload_json) VALUES (?)", (_raw,))
    # A host that wrote a column itself keeps it; a row with both is no work.
    c.exec_driver_sql("INSERT INTO skribl_posts (payload_json, ground) VALUES (?, '#999999')",
                      (json.dumps({"frames": [{"background": {"color": "#000000"}, "photo": {"data": _PIC}}]}),))
    c.exec_driver_sql("INSERT INTO skribl_posts (payload_json, ground, on_photo) VALUES (?, '#abcdef', 0)",
                      (json.dumps({"frames": [{"background": {"color": "#000000"}, "photo": {"data": _PIC}}]}),))
_n_g = len(_GSHAPES) + len(_GRAW) + 1          # the rows the queue holds: the last is no work
_sess_g = _Session9(_eng_g)
_cols_g = lambda: [tuple(r) for r in _sess_g.execute(sa.text("SELECT ground, on_photo FROM skribl_posts ORDER BY id")).fetchall()]
# WHAT CROSSES THE WIRE: every value the extraction sends is short, a picture
# of 120,000 characters among them (read first, while every row is queued).
_wire = _sess_g.execute(sa.text(_bg._extract_sql("sqlite")), {"n": 1000, "last": 0}).fetchall()
_sess_g.rollback()
_longest = max((len(str(v)) for r in _wire for v in r[1:] if v is not None), default=0)
# A DRY RUN WRITES NOTHING, and still pages to the end.
_dry_g = _bg.run(_sess_g, batch=3, write=False, out=_io9.StringIO())
_sess_g.rollback()
_after_dry = _cols_g()
_seen_g, _filled_g, _failed_g = _bg.run(_sess_g, batch=3, write=True, out=_io9.StringIO())
_got_g = _cols_g()
_rows_g = [(lbl, want, (_pyground(pl), _pyphoto(pl)), got) for (lbl, pl, want), got in zip(_GSHAPES, _got_g)]
_rows_g += [(lbl, want, (_pyground(None), _pyphoto(None)), got) for (lbl, _r, want), got in zip(_GRAW, _got_g[len(_GSHAPES):])]
_bad_g = [r for r in _rows_g if not (r[1] == r[2] and r[3][0] == r[1][0] and r[3][1] is not None and bool(r[3][1]) == r[1][1])]
check("a dry run writes nothing, and still looks at every row in the queue, page after page",
      _dry_g == (_n_g, _n_g, 0) and all(g is None for g, p in _after_dry[:-2]) and all(p is None for g, p in _after_dry[:-1]),
      f"dry run {_dry_g}; columns after it {_after_dry[:4]}...")
check("SQLite: --write fills both columns as the player would paint them and as create_post writes them, on every"
      " shape (pages or none, a picture on the second page, a top-level photo beside pages, pages an object, a first"
      " page that is words or null, an empty, false or named colour, a payload that is not one)",
      not _bad_g and not _failed_g,
      "; ".join(f"{lbl}: player {w}, rule {r}, written {g}" for lbl, w, r, g in _bad_g)[:600]
      or f"{len(_rows_g)} shapes agree, {_failed_g} failed batches")
check("...and it looked at every row in the queue, the ones behind the hostile run too, never one with both columns",
      _seen_g == _n_g and _filled_g == _n_g and _got_g[len(_GSHAPES) - 2] == ("#fafafa", 1)
      and _got_g[len(_GSHAPES) - 1] == ("#0d0f14", 0),
      f"{_seen_g} of {_n_g} looked at, {_filled_g} filled; tail {_got_g[len(_GSHAPES) - 2:len(_GSHAPES)]}")
check("...a column a host wrote itself is kept (only a NULL is filled), and a row with both is left as it was",
      _got_g[-2] == ("#999999", 1) and _got_g[-1] == ("#abcdef", 0), f"{_got_g[-2:]}")
check("...and only a few characters of each picture cross the wire, never the payload (a picture of 120,000"
      " characters among them)",
      _longest <= _bg.CUT and "SELECT id, payload_json" not in _bg._extract_sql("sqlite") and len(_wire) == _n_g,
      f"the longest value sent is {_longest} characters; {len(_wire)} rows")
_again_g = _bg.run(_sess_g, batch=3, write=True, out=_io9.StringIO())
check("...and a second run finds nothing to do: the queue is the rows where a column is NULL",
      _again_g == (0, 0, 0), f"second run {_again_g}")
_sess_g.close()

# AS A COMMAND, as a host runs it: a throwaway app on a database at head.
_gdir = tempfile.mkdtemp()
_gdb = os.path.join(_gdir, "ground.db")
alembic(_gdb, "upgrade", "head")
_gcon = sqlite3.connect(_gdb)
for _i in range(7):
    _gcon.execute("insert into skribl_posts (public_id,user_id,title,payload_json,has_audio,created_at,visibility)"
                  " values (?,1,?,?,0,?,'public')",
                  (f"bg{_i}", f"g{_i}", json.dumps({"frames": [{"background": {"color": "#0d0f14"},
                                                                 **({"photo": {"data": _PIC}} if _i % 2 else {})}]}),
                   datetime.now().isoformat()))
_gcon.commit()
_gcon.close()
_gold = os.path.join(_gdir, "old.db")
alembic(_gold, "upgrade", "a7d2c4e9b153")        # the revision before the columns
with open(os.path.join(_gdir, "groundhost.py"), "w") as _fh:
    _fh.write("import os\nfrom flask import Flask\nfrom flask_sqlalchemy import SQLAlchemy\nimport skribl\n"
              "app = Flask('groundhost')\napp.config['SQLALCHEMY_DATABASE_URI'] = os.environ['GROUND_DB']\n"
              "app.config['SECRET_KEY'] = 'groundhost'\ndb = SQLAlchemy()\ndb.init_app(app)\n"
              "skribl.init_skribl(app, session=lambda: db.session, current_user_id=lambda: None, csrf=False)\n")


def _ground_cmd(*args, db=_gdb):
    env = dict(os.environ, GROUND_DB=f"sqlite:///{db}",
               PYTHONPATH=_gdir + os.pathsep + str(ROOT) + os.pathsep + os.environ.get("PYTHONPATH", ""))
    p = subprocess.run([sys.executable, "-m", "skribl.backfill_ground", "--app", "groundhost:app", *args],
                       cwd=ROOT, env=env, capture_output=True, text=True)
    return p.returncode, (p.stdout.strip().splitlines() or [""])[-1], p.stderr.strip()


def _ground_nulls(db=_gdb):
    c = sqlite3.connect(db)
    try:
        return c.execute("select count(*) from skribl_posts where ground is null or on_photo is null").fetchone()[0]
    finally:
        c.close()


_c_dry = _ground_cmd()
_n_dry = _ground_nulls()
_c_cut = _ground_cmd("--write", "--limit", "3", "--batch", "2")
_n_cut = _ground_nulls()
_c_rest = _ground_cmd("--write")
_n_rest = _ground_nulls()
_c_done = _ground_cmd("--write")
_gcon = sqlite3.connect(_gdb)
_g_after = _gcon.execute("select ground, on_photo from skribl_posts order by id").fetchall()
_gcon.close()
check("python -m skribl.backfill_ground: a dry run by default (exit 0, saying so, nothing written); --limit stops"
      " after that many rows, committed; run again it carries on from there and finishes; a third run has nothing"
      " to do",
      _c_dry[0] == 0 and "7 looked at, 7 would fill" in _c_dry[1] and "dry run" in _c_dry[1] and _n_dry == 7
      and _c_cut[0] == 0 and _c_cut[1].startswith("3 looked at, 3 filled") and _n_cut == 4
      and _c_rest[0] == 0 and _c_rest[1].startswith("4 looked at, 4 filled") and _n_rest == 0
      and _c_done[0] == 0 and _c_done[1].startswith("0 looked at, 0 filled")
      and _g_after == [("#0d0f14", _i % 2) for _i in range(7)],
      f"dry {_c_dry[:2]} ({_n_dry} NULL); --limit 3 {_c_cut[:2]} ({_n_cut} NULL); again {_c_rest[:2]} ({_n_rest} NULL);"
      f" once more {_c_done[:2]}; {_g_after}")
_c_batch0 = _ground_cmd("--batch", "0")
_c_noapp = subprocess.run([sys.executable, "-m", "skribl.backfill_ground", "--app", "no_such_module:app"],
                          cwd=ROOT, capture_output=True, text=True)
_c_old = _ground_cmd("--write", db=_gold)
check("...and its exit codes say what happened: 2 it could not run (a batch of 0, an --app that is not there), one"
      " line on stderr; 1 it ran and a batch failed (a database whose columns are not there yet), the last line"
      " saying so",
      _c_batch0[0] == 2 and "--batch" in _c_batch0[2] and _c_noapp.returncode == 2
      and "Traceback" not in _c_noapp.stderr and _c_old[0] == 1 and "FAILED" in _c_old[1],
      f"batch 0: {_c_batch0[0]} {_c_batch0[2][:80]!r}; no app: {_c_noapp.returncode}; before the columns: {_c_old[:2]}")
shutil.rmtree(_gdir, ignore_errors=True)

print("\nHOW A PAPER COMES OFF — its revision fills every paper from before, from its drawing")
# THE GALLERY'S TURNED CORNER (the owner's "D is nice if it's peel", Dec 5): 6b5f7f94da7a keeps how a paper comes off
# beside it (`comes_off`), and fills every row from before from its drawing's wrap.paper.off, Peel where it names
# none or names anything but the other three ways, so a paper posted before the revision turns its corner as one
# posted after it does.
_odir = tempfile.mkdtemp()
_odb = os.path.join(_odir, "off.db")
_o_up1 = alembic(_odb, "upgrade", "262fb84dfd18")        # the revision before it
_o_said = {"peels": {"see": 0}, "lifts": {"see": 0, "off": "lift"}, "slides": {"see": 0, "off": "slide"},
           "unwraps": {"see": 10, "ready": "stars", "off": "unwrap"}, "odd": {"see": 0, "off": "fold"}}
_ocon = sqlite3.connect(_odb)
for _i, (_k, _paper) in enumerate(list(_o_said.items()) + [("bare", None)]):
    _ocon.execute("insert into skribl_posts (public_id,user_id,title,payload_json,has_audio,created_at,visibility)"
                  " values (?,1,?,?,0,?,'public')",
                  (f"off{_i}", _k, json.dumps({"wrap": {"paper": _paper}} if _paper else {}), datetime.now().isoformat()))
    if _paper:
        _ocon.execute("insert into skribl_post_papers (post_id, picture, created_at) values"
                      " ((select id from skribl_posts where public_id = ?), 'data:image/png;base64,AA==', ?)",
                      (f"off{_i}", datetime.now().isoformat()))
_ocon.commit()
_ocon.close()
_o_up2 = alembic(_odb, "upgrade", "head")
_ocon = sqlite3.connect(_odb)
_o_after = dict(_ocon.execute("select s.title, p.comes_off from skribl_post_papers p"
                              " join skribl_posts s on s.id = p.post_id").fetchall())
_ocon.close()
_o_down = alembic(_odb, "downgrade", "262fb84dfd18")
_ocon = sqlite3.connect(_odb)
_o_cols = [c[1] for c in _ocon.execute("pragma table_info(skribl_post_papers)").fetchall()]
_ocon.close()
check("6b5f7f94da7a fills how every paper from before comes off, from its drawing: Lift, Slide and Unwrap as it says,"
      " Peel where it names none or anything else; a drawing in no paper has no row to fill",
      _o_up1.returncode == 0 and _o_up2.returncode == 0
      and _o_after == {"peels": "peel", "lifts": "lift", "slides": "slide", "unwraps": "unwrap", "odd": "peel"},
      f"up {_o_up1.returncode}/{_o_up2.returncode} {(_o_up2.stderr or '').strip()[-160:]!r}; {_o_after}")
check("...and goes back down cleanly, the column with it",
      _o_down.returncode == 0 and "comes_off" not in _o_cols and "tune" in _o_cols,
      f"down {_o_down.returncode}; columns {_o_cols}")
shutil.rmtree(_odir, ignore_errors=True)

print("\nA '%' IN DATABASE_URL — migrations run, and the URL is not printed (v321 preflight, PF-021)")
# alembic's Config is a ConfigParser: a '%' in the URL (a percent-encoded
# password) raised an interpolation error carrying the WHOLE URL, password and
# all, into the deploy log -- and the deploy failed.
_pct_dir = tempfile.mkdtemp()
_pct_db = os.path.join(_pct_dir, "pass%41word.db")
_pr = alembic(_pct_db, "upgrade", "head")
check("upgrade head succeeds on a URL holding '%'", _pr.returncode == 0,
      (_pr.stderr or _pr.stdout).strip().splitlines()[-1][:160] if (_pr.stderr or _pr.stdout).strip() else "")
check("...and nothing it printed repeats the URL", "pass%41word" not in (_pr.stderr + _pr.stdout),
      "the URL is in the output" if "pass%41word" in (_pr.stderr + _pr.stdout) else "")
check("...against the file the URL names, '%' and all", os.path.exists(_pct_db), _pct_db)

bad = [r for r in results if not r[0]]
print(f"\n{'='*62}\n{len(results)-len(bad)}/{len(results)} passed" +
      ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
