"""Documentation that cannot quietly lie.

`stamp_docs.py` generates the assertion totals into a marked stanza in three
documents, and its own generated text promised that "verify_docs.py fails if any
doc disagrees with the recorded run." That file did not exist. The mechanism
built to stop unverifiable claims was itself making one, which is the exact
failure it was written to prevent.

It exists now. It also checks the claims that have actually gone stale in this
project before — suite counts, file counts, version strings — because every one
of them was a number typed once into prose and checked never:

  * the editor's hardcoded version drifted NINE releases
  * README said v118 while app.py said v131
  * three documents claimed 646/19, 615/18 and 345/17 assertions
  * SHA256SUMS claimed 50 files while covering 52
  * an archive was named v137 while the code inside declared v131
  * constraints.txt pinned 16 packages after a 17th became required

Source only. No server, no browser.
"""
import re
import subprocess
import sys
from pathlib import Path
from assertions import make_check

ROOT = Path(__file__).resolve().parents[1]

results = []
check = make_check(results)


BEGIN, END = "<!-- HARNESS-COUNTS -->", "<!-- /HARNESS-COUNTS -->"
# START-HERE.md is the first document a new session reads and was the ONLY one
# not checked here — so it drifted four versions unnoticed, still announcing
# v175's suite and file counts and pointing at a patch that had been renamed.
# The document most likely to be trusted blind is the one that most needs a
# guard.
DOCS = [ROOT / "README.md", ROOT / "harness" / "README.md",
        ROOT / "docs" / "HANDOFF.md", ROOT / "START-HERE.md"]
# The session primer is a current-facing document a new session reads before
# it touches anything, so it gets every check README.md gets — file names,
# suite names, hashes, counts, stale claims — EXCEPT the stanza, which it does
# not carry: it points at the generated records instead of restating them.
# Hence beside DOCS rather than in it.
SESSION = ROOT / "docs" / "SESSION-CONTEXT.md"

def _py_sources():
    """Every Python file that can register a route or read a knob: the demo's
    app, Skribl, and the site beside it (social/, after v330), whose routes are
    as public as Skribl's."""
    out = [Path("app.py")]
    for pkg in ("skribl", "social"):
        out += [p.relative_to(ROOT) for p in (ROOT / pkg).rglob("*.py")]
    return [p for p in out if (ROOT / p).is_file()]


print("\nDOCS — the generated stanza is present and current")
for doc in DOCS:
    check(f"{doc.relative_to(ROOT)} carries the generated stanza",
          doc.is_file() and BEGIN in doc.read_text(encoding="utf-8"),
          "hand-typed totals drift; generated ones cannot")

# NOTE ON ORDERING: this suite runs inside the loop, so it validates the
# PREVIOUS run's record — the runner does not write LAST-RUN.txt until every
# suite has finished. That used to mean a pass here was invalidated seconds
# later. run_harness.sh now re-stamps immediately after writing the record, so
# the docs are current after any run; what this assertion catches is a tree
# COMMITTED with stale stanzas.
#
# AND IT IS NOT APPLICABLE AFTER A PARTIAL RUN, which is the other half of the
# guard stamp_docs.py now carries. A one-suite run still rewrites
# LAST-RUN.txt -- release_run.py drives batches through run_harness.sh and
# accumulates that file, so it cannot stop being written -- but the stanzas are
# deliberately NOT stamped from it any more. Comparing the two then reports a
# disagreement that is the guard working, which would make
# `run_harness.sh one_suite.py && python3 harness/verify_docs.py` red for
# everyone, forever: the single most common command in this project.
#
# So the check asks what the record IS before asking whether the docs match it.
import stamp_docs as _sd_check                                        # noqa: E402

_rec = _sd_check.read_run()
if not _sd_check.covers_tree(_rec):
    print(f"  [n/a ] stamp_docs.py --check — the record describes "
          f"{_sd_check.coverage(_rec)} of {_sd_check.suites_on_disk()} suites, "
          f"so the stanzas are correctly not stamped from it")
else:
    stamp = subprocess.run([sys.executable, "harness/stamp_docs.py", "--check"],
                           cwd=ROOT, capture_output=True, text=True)
    check("stamp_docs.py --check reports the docs as current",
          stamp.returncode == 0,
          (stamp.stdout or stamp.stderr).strip().splitlines()[-1:] and
          (stamp.stdout or stamp.stderr).strip().splitlines()[-1] or "")

print("\nDOCS — every file this documentation names actually exists")
# The stanza promised a verify_docs.py that did not exist. Any harness file
# referenced by name in prose must be real.
named = set()
for doc in DOCS + [ROOT / "ARCHIVE-README.md", SESSION, ROOT / "harness" / "stamp_docs.py"]:
    if doc.is_file():
        named |= set(re.findall(r"\b(verify_[a-z0-9_]+\.py)\b",
                                doc.read_text(encoding="utf-8")))
missing = sorted(n for n in named if not (ROOT / "harness" / n).is_file())
check("no document references a harness suite that does not exist",
      not missing, ", ".join(missing))

# ...and the converse, which nothing checked: every suite ON DISK must be
# named in at least one .md. Six suites sat undocumented while this file
# stayed green — a reader of the docs had no way to learn they existed, and a
# suite nobody can find is a suite nobody maintains. Scans every tracked .md
# in the repo, not just DOCS: a suite documented only in e.g. DECISIONS.md is
# documented.
#
# GENERATED DOCUMENTS DO NOT COUNT AS DOCUMENTATION, and until now they
# did. harness/RELEASE.md carries a per-suite results table listing every suite
# by construction, so "named in at least one .md" was satisfied for ANY suite
# the moment a release run finished — including 17 that no hand-written
# document mentioned at all. The check could not fail for the case it exists
# to catch, which is the same defect as the contrast gate that exempted every
# use of a token by matching its definition.
#
# The whole point is "a suite nobody can find is a suite nobody maintains". A
# reader looking for what verify_posted.py covers is not helped by a row in a
# generated results table saying it passed.
# ONE ENTRY, AND NOT THE FIVE .md IN release_run.GENERATED, which is the
# mistake waiting to be made here. Those five are excluded from the TREE HASH,
# and four of them — README.md, harness/README.md, docs/HANDOFF.md,
# START-HERE.md — are hand-written documents that merely carry a stamped
# stanza. They are exactly where a suite SHOULD be documented, so excluding
# them from this census would gut it.
#
# The question here is different: is the whole file machine-produced? Only
# harness/RELEASE.md is. Do not "fix" this by syncing it with GENERATED — the
# two lists answer different questions and are supposed to differ.
_GENERATED_MD = {"harness/RELEASE.md"}
_all_md_text = "\n".join(
    p.read_text(encoding="utf-8")
    for p in ROOT.rglob("*.md")
    if "__pycache__" not in p.parts and p.is_file()
    and str(p.relative_to(ROOT)).replace("\\", "/") not in _GENERATED_MD)
_undocumented = sorted(
    p.name for p in (ROOT / "harness").glob("verify_*.py")
    if p.name not in _all_md_text)
check("every harness suite on disk is named in at least one .md",
      not _undocumented,
      ", ".join(_undocumented) + " — add each to harness/README.md at least")

# The same rule for the SHARED MODULES, and for the same reason. lib/ is
# where a rule lives once instead of twice, so a module nobody can find is a
# module that gets reimplemented in one of the two editors — which is the exact
# drift verify_parity.py and verify_sharedrules.py exist to catch. Eight of the
# thirty-six were named in no document at all when this check was written, among
# them pressure.js and brushes.js, which both editors depend on.
_undoc_libs = sorted(
    p.name for p in (ROOT / "skribl" / "static" / "lib").glob("*.js")
    if p.name not in _all_md_text)
check("every shared module in lib/ is named in at least one .md",
      not _undoc_libs,
      ", ".join(_undoc_libs) + " — START-HERE.md carries the index of all of them")

# The suite-name check above would not have caught START-HERE.md naming
# `v179-client.patch`, because that is not a verify_*.py. A document that tells
# you how to deploy by applying a patch, and names a patch that is not in the
# tree, is worse than one that says nothing.
paths = set()
for doc in DOCS + [ROOT / "ARCHIVE-README.md", SESSION]:
    if doc.is_file():
        body = doc.read_text(encoding="utf-8")
        # Lookbehind, not \b: the docs name `static/skribl/gifenc.min.js`,
        # which is the SERVED url path and not a file in the tree. Matching
        # mid-path turns every correct reference into a false failure.
        # ...and the name ends at its extension: a .json file named in a doc
        # is not a .js one (START-HERE names the site's hello, a .json).
        paths |= set(re.findall(r"(?<![A-Za-z0-9_/-])((?:docs|skribl|harness|social)/"
                                r"[A-Za-z0-9_./-]+"
                                r"\.(?:py|md|patch|css|js|html|txt|sh))(?![A-Za-z0-9])", body))
# A JINJA TEMPLATE NAME IS A NAMESPACE, NOT A PATH — and the docs have to be
# able to quote one. `{% from 'skribl/_skribl_inline_player.html' import ... %}`
# is what a host types verbatim to embed the in-post player; the file it names
# lives at skribl/templates/skribl/_skribl_inline_player.html, because Jinja
# resolves against the blueprint's template folder. Read as a repo path it is
# missing, and this check called it a lie. Same class of false failure as the
# served /static/skribl/ URLs the lookbehind above already handles: a correct
# reference in a different namespace. Only .html is resolved this way, and only
# after the literal path has failed, so a genuinely missing file still fails.
# Files a CI job PRODUCES rather than files the tree carries. Naming one in a
# document is not a broken reference — it is how a reader learns the artefact
# exists and where it lands. Kept as an explicit short list rather than a
# pattern, so adding one is a decision: an entry here is a promise that
# something actually writes it.
_PRODUCED = {
    # Written by the 'mp4 (real Chrome)' job in .github/workflows/harness.yml,
    # read by release_run.mp4_attestation(). Absent from a normal checkout by
    # design — it is evidence about a specific tree, not source.
    "harness/MP4-ATTESTATION.txt",
    # Written by the 'postgres' job in the same workflow, read by
    # release_run.postgres_attestation(). Absent from a checkout for the same
    # reason: evidence about a specific tree, not source.
    "harness/POSTGRES-ATTESTATION.txt",
}


def _resolves(rel):
    if (ROOT / rel).is_file():
        return True
    if rel in _PRODUCED:
        return True
    # The site's templates are namespaced the same way (social/templates/
    # social/...), so 'social/home.html' is a Jinja name a doc may quote.
    pkg = rel.split("/", 1)[0]
    return (pkg in ("skribl", "social") and rel.endswith(".html")
            and (ROOT / pkg / "templates" / rel).is_file())


gone = sorted(p for p in paths if not _resolves(p))
check("no document names a repo file that is not there",
      not gone, ", ".join(gone))

# The reverse of the check above, in two dimensions the docs had drifted
# on unnoticed. Both were found by cross-checking the tree against every .md and
# both had real gaps; neither could have been found by reading, because what is
# missing from a document is invisible while you read it.

# EVERY REGISTERED ROUTE MUST BE NAMED SOMEWHERE. `/library` was registered by
# the blueprint and appeared in no document at all — so a host mounting Skribl
# got that route in their own URL space, serving an unsealed concept preview,
# with nothing in INTEGRATION.md's route list to warn them. A route is the most
# public surface this project has; an undocumented one is a surprise delivered
# to somebody else's users. <public_id> and <id> are the same placeholder as far
# as this check is concerned — the docs use the shorter spelling.
_src = "".join((ROOT / p).read_text(encoding="utf-8")
               for p in _py_sources())
_routes = set(re.findall(r'@\w+\.(?:route|get|post|put|delete|patch)\('
                         r'\s*["\']([^"\']+)', _src))
_undoc_routes = sorted(r for r in _routes
                       if r not in _all_md_text
                       and r.replace("public_id", "id") not in _all_md_text)
check("every route the blueprint registers is named in at least one .md",
      not _undoc_routes,
      ", ".join(_undoc_routes) + " — README.md's route table and "
      "docs/INTEGRATION.md's list are where a host looks")

# THE README ROUTE-TABLE GATE LIVED HERE AND IS GONE. It asserted that
# README.md's "## Routes" table named every method+path the blueprint
# registers, after v281 found it missing GET /media/<key>, PATCH and DELETE —
# the last being the whole revocation capability. harness/gen_docs.py now
# GENERATES that table from routes.py, with each purpose taken from the
# handler's own docstring, so the table cannot be missing a route that exists.
# The check above still stands and is doing different work: it asks whether a
# route is named in ANY .md, which catches a route documented nowhere at all.

# EVERY SKRIBL_* THE CODE READS MUST BE NAMED SOMEWHERE. Six were not:
# SKRIBL_RATE_HMAC_KEY, SKRIBL_ALLOW_EPHEMERAL_SECRET, SKRIBL_FORCE_SECURE_COOKIES,
# SKRIBL_MAX_REQUEST_BYTES, SKRIBL_MAX_GROUPS_PER_FRAME, SKRIBL_RATE_CLEANUP_BATCH.
# The first three change SECURITY behaviour — whether cookies are Secure,
# whether a placeholder SECRET_KEY boots, and what salts the rate limiter's
# identity hash — and a deployer who never learns a knob exists cannot set it.
# .env.example counts as documentation here: it is the file they actually open.
_env_named = _all_md_text + (ROOT / ".env.example").read_text(encoding="utf-8")
# `os.getenv` is in the alternation because nothing in the tree uses it TODAY
# and a check that only holds while one spelling is in fashion is not a check:
# the next `os.getenv("SKRIBL_...")` would have been read by nobody and gated
# by nothing.
_env_read = set(re.findall(r'(?:environ(?:\.get)?|getenv)\(\s*["\']([A-Z_][A-Z0-9_]*)["\']', _src))
_env_read |= set(re.findall(r'_env_(?:int|bool|str)\(\s*["\']([A-Z_][A-Z0-9_]*)["\']', _src))
_env_read |= set(re.findall(r'config\.get\(\s*["\']([A-Z_][A-Z0-9_]*)["\']', _src))
_undoc_env = sorted(v for v in _env_read
                    if v.startswith("SKRIBL_") and v not in _env_named)
check("every SKRIBL_* the code reads is named in a doc or .env.example",
      not _undoc_env,
      ", ".join(_undoc_env) + " — a knob nobody can find is a knob nobody sets")

# The harness's own dependencies were declared NOWHERE until this release.
# harness/README.md said `pip install flask_sqlalchemy` — one package of the
# eight a run needs — and neither Playwright nor Pillow appeared in any file. A
# release run reached batch 42 of 44 before dying on the absence of Pillow, and
# verify_sizeclass.py had been reporting 81/82 with eight assertions silently
# not running. Test-only deps are deliberately NOT in the root requirements.txt,
# which is the production runtime and the hashed lock; they live in
# harness/requirements.txt, and this asserts that file actually covers what the
# suites import.
_HARNESS_REQ = ROOT / "harness" / "requirements.txt"
check("harness/requirements.txt exists", _HARNESS_REQ.is_file(),
      "the harness's dependencies must be declared somewhere a fresh container can read")
if _HARNESS_REQ.is_file():
    # PARSE REQUIREMENT LINES, do not substring-search the file. The first
    # version of this checked `name in text.lower()` and its own mutation test
    # caught it out: deleting the Pillow requirement left the word "Pillow" in
    # the explanatory comment above it, so the gate passed on a MENTION of a
    # dependency that was no longer declared. A comment is not an install.
    def _declared_names(*paths):
        out = set()
        for path in paths:
            for line in path.read_text(encoding="utf-8").splitlines():
                line = line.split("#", 1)[0].strip()
                if not line or line.startswith("-"):
                    continue
                out.add(re.split(r"[<>=!~\[;\s]", line, 1)[0].strip().lower())
        return out
    _declared = _declared_names(_HARNESS_REQ, ROOT / "requirements.txt")
    _IMPORT_TO_DIST = {"PIL": "pillow", "playwright": "playwright",
                       "flask": "flask", "sqlalchemy": "sqlalchemy",
                       "psycopg": "psycopg", "alembic": "alembic",
                       "dotenv": "python-dotenv", "gunicorn": "gunicorn"}
    _imported = set()
    for _s in (ROOT / "harness").glob("verify_*.py"):
        _t = _s.read_text(encoding="utf-8")
        for _mod, _dist in _IMPORT_TO_DIST.items():
            if re.search(r"^\s*(?:from|import)\s+" + re.escape(_mod) + r"\b", _t, re.M):
                _imported.add(_dist)
    _missing_dep = sorted(d for d in _imported if d.lower() not in _declared)
    check("every third-party module the suites import is declared",
          not _missing_dep,
          ", ".join(_missing_dep) + " — an undeclared test dep is a run that dies at batch 42")

print("\nDOCS — no volatile release fact is typed by hand")
# A tree hash written into prose cannot be kept true: it describes the tree it
# is written into, so writing it changes it. START-HERE.md carried one, it went
# stale within the same session, and an external reviewer reasonably concluded
# the archive could not be trusted to be the tree the recorded run executed on
# — even though it reproduced its LAST-RUN hash exactly. A wrong hash in a
# document is worse than no hash, because it looks like provenance.
# The stamped stanza already carries the tree; docs must point at it.
_HEXY = re.compile(r"\b[0-9a-f]{32,}\b")
typed = []
for doc in DOCS + [ROOT / "ARCHIVE-README.md", SESSION]:
    if not doc.is_file():
        continue
    body = doc.read_text(encoding="utf-8")
    body = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END), "", body, flags=re.S)
    if _HEXY.search(body):
        typed.append(doc.relative_to(ROOT))
check("no current document hand-types a tree hash outside the generated stanza",
      not typed, ", ".join(str(d) for d in typed))

print("\nDOCS — the two generated-file lists agree")
# run_harness.sh and release_run.py each exclude generated documents from the
# tree hash. They must exclude the SAME ones: START-HERE.md was added to
# stamp_docs.py without being added to run_harness.sh, and the tree hash
# immediately stopped reproducing. Drift between these lists is silent.
_sh = (ROOT / "harness" / "run_harness.sh").read_text(encoding="utf-8")
_py = (ROOT / "harness" / "release_run.py").read_text(encoding="utf-8")
# Only the generated-DOCUMENT exclusions are comparable. run_harness.sh also
# excludes path CLASSES from its `git ls-files` branch (__pycache__, .pyc,
# instance/) which the find branch gets from find's own -not clauses and which
# release_run.py hardcodes in tree_files() — those are the same rule expressed
# three ways, not a list that can drift out of step with GENERATED.
_sh_names = {n for n in re.findall(r"-e '([^']+)'", _sh)
             if not n.startswith("^") and not n.startswith("\\.")
             and not n.endswith("/")}
_py_names = set(re.findall(r'"([A-Za-z0-9_./-]+\.(?:md|txt|log))"',
                           re.search(r"GENERATED = \{(.*?)\}", _py, re.S).group(1)))
_py_names.add("SHA256SUMS")
check("run_harness.sh and release_run.py exclude the same generated files",
      _sh_names == _py_names,
      f"only in run_harness: {sorted(_sh_names - _py_names)}; "
      f"only in release_run: {sorted(_py_names - _sh_names)}")
# AND EVERY LOG A SUITE LEAVES IN harness/ IS ON BOTH LISTS (v331's seal). The
# tree hash is taken over every file on disk, ignored or not, so a log a suite
# writes beside itself moves the hash of the tree it was run on. verify_postgres
# gained a third host, for drafts, after v330, and its log was put in
# .gitignore and on neither list: the postgres job's attestation, written after
# the battery, named a tree no seal could freeze, and the v331 seal had to
# start again. Read off the suites' own path joins, the mechanism that writes.
_suite_logs = sorted({"harness/" + n
                      for p in (ROOT / "harness").glob("verify_*.py")
                      for n in re.findall(r'ROOT\s*/\s*"harness"\s*/\s*"([^"]+\.log)"',
                                          p.read_text(encoding="utf-8"))})
check("every log a suite writes into harness/ is left out of the tree hash by both lists",
      bool(_suite_logs) and all(n in _py_names and n in _sh_names for n in _suite_logs),
      f"suite logs {_suite_logs}; missing from release_run: "
      f"{[n for n in _suite_logs if n not in _py_names]}; missing from run_harness: "
      f"{[n for n in _suite_logs if n not in _sh_names]}")

print("\nDOCS — every suite has its place in the seal")
# release_run.py refuses to start while a suite on disk is in no batch, and
# that refusal came only at the seal: after v326, five new suites reached main
# in no batch over five pull requests, and nothing said so until the next
# seal's dry run. Asked here, it is said on the pull request that adds one.
import release_run as _rr_cov                                        # noqa: E402
_on_disk = sorted(p.name for p in (ROOT / "harness").glob("verify_*.py"))
_listed = [s for b in _rr_cov.BATCHES for s in b]
_unplaced = [s for s in _on_disk if s not in _listed]
_twice = sorted({s for s in _listed if _listed.count(s) > 1})
_gone = [s for s in _listed if s not in _on_disk]
check("every suite on disk is in exactly one of release_run.py's batches",
      not (_unplaced or _twice or _gone),
      f"in no batch: {_unplaced}; listed twice: {_twice}; listed, not on disk: {_gone}"
      if (_unplaced or _twice or _gone) else f"all {len(_on_disk)} suites placed once")

print("\nDOCS — the deployed runtime is pinned, and it is the one tested")
# constraints.txt is a hash-locked cp312 environment. Render's default Python
# depends on when the service was created and can move under you, so an
# unpinned deployment resolves requirements.txt fresh at build time and runs
# versions no assertion here ever exercised — two applications, one repo. The
# pin lives in .python-version (and should be mirrored by PYTHON_VERSION on the
# service) so it travels with the code rather than living in a dashboard.
_pyver = ROOT / ".python-version"
check("the repository pins a Python version", _pyver.is_file(),
      "an unpinned runtime means the lock describes an environment nobody runs")
if _pyver.is_file():
    _want = _pyver.read_text().strip()
    _have = f"{sys.version_info.major}.{sys.version_info.minor}"
    check("and the harness is running on that version",
          _want.split(".")[:2] == _have.split(".")[:2],
          f"pinned {_want!r}, running {_have!r} — evidence produced on a "
          "different interpreter from the deployed one describes nothing")
    check("the lock is built for the pinned version",
          f"cp{_want.replace('.', '')}" in (ROOT / "constraints.txt").read_text(),
          f"constraints.txt carries no cp{_want.replace('.', '')} marker")

print("\nDOCS — the archive reports one version, everywhere")
# The delivered zip was once named v180 while the directory, SKRIBL_VERSION and
# every document said v179. One artifact, one identity.
_ver = re.search(r'SKRIBL_VERSION\s*=\s*"([^"]+)"',
                 (ROOT / "skribl" / "core.py").read_text(encoding="utf-8"))
_v = _ver.group(1) if _ver else None
# The archive is distributed as skribl-<version>/, and the name carrying the
# version is how you can tell two unpacked drops apart in a downloads folder.
# A GIT CHECKOUT is named after the repository, not the release, so this cannot
# apply there — it would fail permanently for everyone working in the repo,
# which is how an assertion gets ignored rather than fixed.
if (ROOT / ".git").exists():
    check("archive naming: skipped, this is a git checkout",
          True, f"directory {ROOT.name!r} — the version lives in skribl/core.py")
else:
    # harness/package.py names each package skribl-<version>-<kind>, so the
    # version is in the middle: asking that the name END in it was red on every
    # zip the release built, and the v328 auditor renamed the folder to get past
    # it (AUD-001). The name is the packager's, or the packager's without its kind.
    check("the archive directory name carries SKRIBL_VERSION",
          bool(_v) and re.fullmatch(rf"skribl-{re.escape(_v)}(-source|-runtime|-evidence)?",
                                    ROOT.name) is not None,
          f"directory {ROOT.name!r} against SKRIBL_VERSION {_v!r}")

print("\nDOCS — suite counts match what is on disk")
on_disk = sorted(p.name for p in (ROOT / "harness").glob("verify_*.py"))
claims = []
# docs/HANDOFF.md is a CHANGELOG: "112 assertions across 8 suites (was 60 across
# 5)" is a true statement about v-something, not a claim about this tree. Only
# documents that describe the current state are checked.
# The documents that describe the tree AS IT IS, as opposed to the changelogs
# (DECISIONS.md, docs/HANDOFF.md, docs/REFACTOR-v132.md), whose entries are
# true of the version they sit under and are deliberately not maintained. The
# integration guide, the direction notes and the examples README were outside
# this list until v279 for no reason anybody wrote down — they are read by the
# same people as README.md and go stale the same way.
_current = [ROOT / "README.md", ROOT / "harness" / "README.md",
            ROOT / "ARCHIVE-README.md", ROOT / "START-HERE.md",
            ROOT / "docs" / "INTEGRATION.md", ROOT / "FUTURE.md",
            ROOT / "DESIGN-DIRECTION.md", ROOT / "examples" / "README.md",
            SESSION]
for doc in _current:
    if not doc.is_file():
        continue
    body = doc.read_text(encoding="utf-8")
    # Ignore numbers inside the generated stanza — those are stamped, not typed.
    body = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END), "", body, flags=re.S)
    for m in re.finditer(r"\b(\d+)\s+suites\b", body):
        claims.append((doc.relative_to(ROOT), int(m.group(1))))

# ...AND THE SAME FOR ASSERTION COUNTS, which WORKING-AGREEMENTS.md forbids outside the
# generated stanza in exactly these words and which nothing enforced. Two were
# typed into current documents while answering an audit — "the tree carried
# 4,392 assertions" — and both would have been wrong the moment the next seal
# ran. The suite-count check above has existed for releases; this is its twin,
# missing because the rule was written down and the gate was not.
#
# Any four-or-more-digit number followed by "assertion(s)" is refused: totals
# are that size and a sentence about "two assertions" is not.
_typed_counts = []
for doc in _current:
    if not doc.is_file():
        continue
    body = doc.read_text(encoding="utf-8")
    body = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END), "", body, flags=re.S)
    for m in re.finditer(r"\b(\d[\d,]{3,})\s+assertions?\b", body):
        _typed_counts.append(f"{doc.relative_to(ROOT)}: {m.group(1)}")
check("no current document hand-types an assertion total",
      not _typed_counts,
      "; ".join(_typed_counts) + " — point at harness/RELEASE.md instead; a "
      "typed total is wrong from the next seal onward and looks authoritative")
wrong = [(d, n) for d, n in claims if n != len(on_disk)]
check(f"no hand-typed suite count disagrees with the {len(on_disk)} on disk",
      not wrong, "; ".join(f"{d} says {n}" for d, n in wrong))

print("\nDOCS — the version string is single-sourced")
src = None
for cand in (ROOT / "skribl" / "core.py", ROOT / "app.py"):
    if cand.is_file() and "SKRIBL_VERSION" in cand.read_text(encoding="utf-8"):
        src = cand
        break
check("SKRIBL_VERSION is defined exactly once, in one file", src is not None)
if src:
    version = re.search(r'SKRIBL_VERSION\s*=\s*"([^"]+)"',
                        src.read_text(encoding="utf-8")).group(1)
    print(f"    SKRIBL_VERSION = {version}")
    # Any vNNN in prose that is NOT the current version must be historical
    # narrative, never a claim about what this tree IS.
    readme = (ROOT / "ARCHIVE-README.md")
    if readme.is_file():
        head = readme.read_text(encoding="utf-8")[:600]
        check("ARCHIVE-README states the real source version up front",
              version in head,
              f"the archive must lead with {version}, not a stage label")

print("\nDOCS — version and file-count claims match reality")
# These are the exact claims that went stale and were NOT caught: README said
# "Current version v118" while the code said v135, pointed at app.py for a
# constant that lives in skribl/core.py, and said SHA256SUMS "covers all 50
# files" while it covered 82. The checker claimed to prevent this class of drift
# and did not test for it.
if src:
    for doc in [ROOT / "README.md", ROOT / "ARCHIVE-README.md"]:
        if not doc.is_file():
            continue
        body = doc.read_text(encoding="utf-8")
        body_nostanza = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END), "",
                               body, flags=re.S)
        stated = re.findall(r"[Cc]urrent version[^\n]*?\*\*(v\d+)\*\*",
                            body_nostanza)
        stated += re.findall(r"Source version:[^\n]*?\"(v\d+)\"", body_nostanza)
        wrong_v = [v for v in stated if v != version]
        check(f"{doc.relative_to(ROOT)} states the real version",
              not wrong_v, f"says {wrong_v}, code says {version}")

        # Any claim of the form "covers all N files" must match SHA256SUMS.
        sums = ROOT / "SHA256SUMS"
        if sums.is_file():
            actual = len(re.findall(r"^[0-9a-f]{64}\s", sums.read_text(encoding="utf-8"), re.M))
            claims_n = [int(n) for n in re.findall(r"covers all (\d+) files", body_nostanza)]
            bad_n = [n for n in claims_n if n != actual]
            check(f"{doc.relative_to(ROOT)}: any file-count claim matches SHA256SUMS",
                  not bad_n, f"claims {bad_n}, manifest has {actual}")

    # The constant must be documented where it actually lives.
    rel = str(src.relative_to(ROOT))
    readme = (ROOT / "README.md")
    if readme.is_file():
        body = readme.read_text(encoding="utf-8")
        misdirect = re.findall(r"`SKRIBL_VERSION` in `([^`]+)`", body)
        check("README points at the file that really defines SKRIBL_VERSION",
              all(m == rel for m in misdirect),
              f"points at {misdirect}, it lives in {rel}")

    # Model-table counts drift the same way.
    init = (ROOT / "skribl" / "__init__.py")
    if init.is_file():
        # Count the mapped tables by PARSING models.py, not by importing the
        # package — importing skribl pulls in Flask, and this suite is
        # deliberately source-only so it runs anywhere.
        models_src = (ROOT / "skribl" / "models.py").read_text(encoding="utf-8")
        n_tables = len(re.findall(r"^\s*__tablename__\s*=", models_src, re.M))
        words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
                 "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
                 "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14}
        claimed = [words[w] for w in re.findall(
            r"Skribl's (one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen)\s*\n?\s*tables",
            init.read_text(encoding="utf-8"))]
        # AND A CLAIM IS FOUND AT ALL: the words are read through the map
        # above, so a count the map has no word for ("nine", when the ninth
        # table came) matched nothing, and nothing claimed agreed vacuously.
        check("the documented model-table count matches the metadata",
              bool(claimed) and all(c == n_tables for c in claimed),
              f"claims {claimed}, metadata has {n_tables}")

print("\nDOCS — the stamp has exactly one place to write in each document")
# NEARLY SHIPPED THIS. The v281 notes described the generated-stanza pattern and
# quoted its marker literally, so START-HERE.md ended up with TWO opening
# markers — one in prose, hundreds of lines above the real stanza. stamp_docs.py
# finds the first BEGIN and the first END after it, so the next stamp would have
# replaced everything between a sentence and the real stanza with a counts line,
# silently deleting the section in between.
#
# It was caught by diffing what the stamp WOULD write instead of running it,
# which is the same rule the rest of this release argues for: calibrate before
# believing. This assertion is the cheap permanent version of that check.
_STAMPED = {"START-HERE.md", "README.md", "docs/HANDOFF.md", "harness/README.md"}
_BEGIN, _END = "<!-- HARNESS-COUNTS -->", "<!-- /HARNESS-COUNTS -->"
_marker_bad = []
for _rel in sorted(_STAMPED):
    _f = ROOT / _rel
    if not _f.is_file():
        _marker_bad.append(f"{_rel}: missing")
        continue
    _t = _f.read_text(encoding="utf-8")
    _o, _c = _t.count(_BEGIN), _t.count(_END)
    if _o != 1 or _c != 1:
        _marker_bad.append(f"{_rel}: {_o} opening, {_c} closing")
    elif _t.index(_BEGIN) > _t.index(_END):
        _marker_bad.append(f"{_rel}: closing marker precedes the opening one")
check("each stamped document has exactly one HARNESS-COUNTS region",
      not _marker_bad,
      "; ".join(_marker_bad) +
      " — stamp_docs.py writes between the FIRST pair it finds, so a second "
      "marker anywhere (a doc quoting the pattern, say) makes the next stamp "
      "delete everything in between"
      if _marker_bad else
      f"{len(_STAMPED)} documents, one well-formed region each")

# THE GENERATED TABLES MUST BE CURRENT, and this ONE assertion replaces the TWO
# bespoke censuses v281 wrote — the shared-module index check in
# verify_surfaces.py and the README route-table check above. Both compared a
# hand-maintained table against source; harness/gen_docs.py now writes those
# tables FROM source, so what is left to verify is only that nobody edited the
# generated region by hand or changed the source without regenerating.
#
# That is the whole argument for deriving over gating: one check that a
# generator ran, instead of one bespoke matcher per duplicated fact.
_gen = subprocess.run([sys.executable, str(ROOT / "harness" / "gen_docs.py"), "--check"],
                capture_output=True, text=True, cwd=str(ROOT))
check("the generated documentation tables are current",
      _gen.returncode == 0,
      (_gen.stdout + _gen.stderr).strip().replace("\n", "; ") or
      "harness/gen_docs.py --check failed")

# THE ASSERTION FORMAT IS A HARNESS-WIDE CONTRACT. run_harness.sh parses
# "  [PASS] ..." lines and the "N/M passed" summary out of every suite's
# stdout, so a change to how check() renders is not a cosmetic edit — it
# reads downstream as suites failing or vanishing. All 99 suites now share
# one implementation (harness/assertions.py), which makes that contract a
# single point of failure and therefore worth asserting on every run.
#
# The self-test compares the shared check() against the literal strings the
# NINE hand-written variants used to produce, including the one suite that
# rendered "→" instead of "—".
_fmt = subprocess.run([sys.executable, str(ROOT / "harness" / "assertions.py")],
                      capture_output=True, text=True, cwd=str(ROOT))
check("the shared check() still renders every historical variant",
      _fmt.returncode == 0,
      (_fmt.stdout + _fmt.stderr).strip().splitlines()[-1]
      if (_fmt.stdout or _fmt.stderr) else "harness/assertions.py self-test failed")

# Marker integrity for the GEN regions too, for the same reason it exists for
# HARNESS-COUNTS: a second opening marker anywhere in the file (a note quoting
# the pattern, say) makes the next generation replace everything in between.
_GEN_REGIONS = [("MODULE-INDEX", "START-HERE.md"), ("ROUTES", "README.md")]
_gen_bad = []
for _name, _rel in _GEN_REGIONS:
    _t = (ROOT / _rel).read_text(encoding="utf-8")
    _o, _c = _t.count(f"<!-- GEN:{_name} -->"), _t.count(f"<!-- /GEN:{_name} -->")
    if _o != 1 or _c != 1:
        _gen_bad.append(f"{_rel}:{_name} has {_o} opening, {_c} closing")
    elif _t.index(f"<!-- GEN:{_name} -->") > _t.index(f"<!-- /GEN:{_name} -->"):
        _gen_bad.append(f"{_rel}:{_name} closes before it opens")
check("each generated table has exactly one well-formed region",
      not _gen_bad, "; ".join(_gen_bad) or
      f"{len(_GEN_REGIONS)} generated regions, one marker pair each")

print("\nDOCS — the two generated records describe the SAME run")
# There are two generators: run_harness.sh writes LAST-RUN.txt (and stamp_docs.py
# stamps the docs from it), and release_run.py writes RELEASE.md. release_run
# drives the runner one BATCH at a time, so LAST-RUN.txt described only the last
# batch — and a finished 42-suite release published "78 assertions across 2
# suites" in README.md beside "1693 across 42" in RELEASE.md. Two machine-
# generated numbers contradicting each other is not better than one typed one.
_rel = ROOT / "harness" / "RELEASE.md"
_lr = ROOT / "harness" / "LAST-RUN.txt"
# Only comparable when LAST-RUN.txt was written BY a release run. A targeted
# `run_harness.sh verify_x.py` legitimately overwrites the record with one
# suite, and demanding that agree with RELEASE.md would fail every ordinary
# invocation. Like the stamped stanzas, this therefore validates the PREVIOUS
# release — verify_docs runs inside the suite loop, so it cannot see a record
# that has not been written yet.
# NOT APPLICABLE IS NOT SKIPPED, AND THE SUMMARY NOW SAYS WHICH. These two run
# only when LAST-RUN.txt holds a whole-run record. Inside release_run.py it does
# not — verify_docs runs in batch 9 of 52, when the record describes batch 8 —
# so the suite honestly reports 81 where CI, running all 99 in one invocation,
# reports 83. Both numbers were correct and the record could not tell them
# apart, which let a release summary and its own evidence disagree without
# either being false. "Skipped" would have been the wrong word: it implies
# coverage debt, and these are structurally inapplicable until the whole-run
# artifact exists.
_not_applicable = []
if _rel.is_file() and _lr.is_file() and "whole release run" in _lr.read_text(encoding="utf-8"):
    _rel_n = re.search(r"^\s*assertions\s+(\d+)", _rel.read_text(encoding="utf-8"), re.M)
    _lr_n = re.search(r"^assertions passed:\s*(\d+)", _lr.read_text(encoding="utf-8"), re.M)
    check("RELEASE.md and LAST-RUN.txt agree on the assertion count",
          bool(_rel_n and _lr_n) and _rel_n.group(1) == _lr_n.group(1),
          f"RELEASE.md says {_rel_n.group(1) if _rel_n else '?'}, "
          f"LAST-RUN.txt says {_lr_n.group(1) if _lr_n else '?'} — a release run "
          "must rewrite the record for the WHOLE run, not leave the final batch "
          "standing as it")
    _rel_t = re.search(r"^\s*tested tree hash\s+([0-9a-f]{64})", _rel.read_text(encoding="utf-8"), re.M)
    _lr_t = re.search(r"^Tree SHA-256\s*:\s*([0-9a-f]{64})", _lr.read_text(encoding="utf-8"), re.M)
    check("and on the tree they were produced from",
          bool(_rel_t and _lr_t) and _rel_t.group(1) == _lr_t.group(1),
          "one of them describes a different tree")
else:
    # SAY SO, AND SAY IT WITH THE RIGHT WORD. Not running this pair is
    # legitimate — a targeted run_harness.sh invocation owns LAST-RUN.txt and
    # has no whole-run record to compare — but doing it QUIETLY means the suite
    # reports 81/81 in one place and 83/83 in another with nothing to explain
    # the gap, and the reader's first guess is that two assertions regressed.
    # That is not hypothetical: a v283 release summary and its own evidence
    # disagreed exactly this way, and neither was false.
    #
    # NOT APPLICABLE, NOT SKIPPED. "Skipped" implies coverage debt; these are
    # structurally inapplicable until the whole-run artifact exists, and they
    # run and pass the moment it does. The distinction is the point — the
    # denominator is what needed exposing, not another subsystem.
    _not_applicable = ["RELEASE.md and LAST-RUN.txt agree on the assertion count",
                       "and on the tree they were produced from"]
    print("    NOT APPLICABLE (2 assertions): harness/LAST-RUN.txt is not a "
          "whole-run record, so there is nothing to compare RELEASE.md against.")
    print("    They run in any single invocation that covers the whole suite "
          "set — CI, or a bare ./harness/run_harness.sh.")

print("\nDOCS — a run with skips is not published as 'all green'")# The runner reports PASS WITH SKIPS when nothing failed but something was
# skipped; the stanza generator decided on failures alone and wrote "all green",
# then listed the skipped suites and said a skip is not evidence of coverage —
# two contradictory claims in one generated block. Now that a bare run expands to
# every suite, PASS WITH SKIPS is the ORDINARY outcome: a SQLite run skips the
# PostgreSQL suite and a Chromium without H.264 skips the MP4 suite.
sys.path.insert(0, str(ROOT / "harness"))
import stamp_docs as _sd

_base = dict(assertions=10, suites=1, engine="sqlite", version="vX", tree="t")
_clean = _sd._headline(dict(_base, skipped=[], problems=[]))
_skips = _sd._headline(dict(_base, skipped=["verify_mp4.py"], problems=[]))
_fails = _sd._headline(dict(_base, skipped=[], problems=["verify_feed.py"]))
check("a clean run is reported as all green", "all green" in _clean, _clean[:50])
check("a run WITH SKIPS is not called all green", "all green" not in _skips,
      _skips[:60])
check("and is reported as PASS WITH SKIPS", "PASS WITH SKIPS" in _skips,
      _skips[:60])
check("a run with failures is reported as NOT GREEN",
      "NOT GREEN" in _fails and "all green" not in _fails, _fails[:60])

print("\nDOCS — the release headline cannot outrun its external evidence")
# P1-M-01 (outside review of v285). The top-level word was `PASS`, computed from
# `ok = not failed and not never` — the LOCAL suite ledger only. A skip lands in
# `skipped`, never in `failed`, and mp4_attestation() is rendered beside the
# result rather than gating it, so `result PASS` could sit above a STALE
# attestation and a postgres lane nobody had run. The gate is deliberate and did
# not change; the label did. These pin the split so it cannot quietly re-merge.
import release_run as _rr

check("a green local run with every external lane attested is a FULL RELEASE PASS",
      _rr.release_status(True, [], "clean") == "FULL RELEASE PASS",
      _rr.release_status(True, [], "clean"))
# MUTATION — the case that motivated the finding. If this ever reports FULL
# RELEASE PASS again, the headline has gone back to outrunning the evidence.
check("MUTATION: a green local run with a PENDING lane is NOT a full release pass",
      _rr.release_status(True, ["verify_postgres.py — claimed"], "clean")
      == "LOCAL PASS — EXTERNAL COVERAGE PENDING",
      _rr.release_status(True, ["x"], "clean"))
check("MUTATION: a local failure is FAIL whatever the lanes say",
      _rr.release_status(False, [], "clean") == "FAIL"
      and _rr.release_status(False, ["x"], "dirty") == "FAIL")

print("\nDOCS — a red in the seal runs once more alone, and what it saved is named")
# The owner's rule, Dec 7 ("Yes, add the re-run-alone rule"), after the v331
# seal's six starts: a suite red in its batch, or silent, runs once more alone
# on the frozen tree (release_run.again_alone()). Green alone it counts, as
# red-then-green, its first red kept; red again it fails. The whole decision
# is that function, so it is driven here with staged suites, as covers_tree()
# is below: a rule whose only test is a seal of six hours is a rule nobody
# re-checks.
_alone_calls = []


def _alone(name):
    _alone_calls.append(name)
    return ({"b.py": [("b.py", "pass", "3/3 passed")],
             "e.py": [("e.py", "FAIL", "exit 1, 1/2 passed")]}.get(name, []),
            "/logs/" + name)


_arows, _again = _rr.again_alone(
    [("a.py", "pass", "2/2 passed"), ("b.py", "FAIL", "exit 1, 2/3 passed"),
     ("c.py", "skip", "no H.264"), ("e.py", "FAIL", "exit 1, 0/2 passed")],
    ["f.py"], _alone)
_aby = {r[0]: r for r in _arows}
check("a suite red in its batch and green alone counts, as red-then-green, with its first red kept",
      _aby.get("b.py", ("", "", ""))[1] == "again"
      and _aby["b.py"][2].startswith("3/3 passed alone")
      and "red in its batch: exit 1, 2/3 passed" in _aby["b.py"][2]
      and [(a["suite"], a["green"], a["log"]) for a in _again][:1] == [("b.py", True, "/logs/b.py")],
      {"rows": _arows, "again": _again})
check("red again alone is a failure, and a suite silent twice still reported nothing",
      _aby.get("e.py", ("", ""))[1] == "FAIL" and "f.py" not in _aby
      and [(a["suite"], a["green"]) for a in _again[1:]] == [("e.py", False), ("f.py", False)],
      {"rows": _arows, "again": _again})
check("only a red runs again: a pass and a skip are left as they were",
      _alone_calls == ["b.py", "e.py", "f.py"]
      and _aby.get("a.py") == ("a.py", "pass", "2/2 passed")
      and _aby.get("c.py") == ("c.py", "skip", "no H.264"), _alone_calls)
# The record carries it to the docs: release_run writes the line, stamp_docs
# reads it into the headline, which then names the suites and is not "all
# green". Read through read_run() from a record of the seal's own shape.
import tempfile as _atmp  # noqa: E402
_lr_real = _sd.LAST_RUN
_lr_tmp = Path(_atmp.mkdtemp()) / "LAST-RUN.txt"
_lr_tmp.write_text("================ AGGREGATE (machine-generated) ================\n"
                   "  verify_a.py: ok — 2/2 passed\n"
                   "  verify_b.py: ok — 3/3 passed alone; red in its batch: exit 1, 2/3 passed\n"
                   "suites with problems: 0\n"
                   "suites red, then green alone: 1 (verify_b.py)\n", encoding="utf-8")
try:
    _sd.LAST_RUN = _lr_tmp
    _arun = _sd.read_run()
finally:
    _sd.LAST_RUN = _lr_real
_ahead = _sd._headline(dict(_base, skipped=[], problems=[], again=_arun["again"]))
check("the docs' headline names what the rule saved, and does not call that run all green",
      _arun["again"] == ["verify_b.py"] and _arun["suites"] == 2 and not _arun["problems"]
      and "all green" not in _ahead and "(verify_b.py)" in _ahead
      and "suites red, then green alone: " in (ROOT / "harness" / "release_run.py").read_text(encoding="utf-8"),
      {"read": _arun.get("again"), "headline": _ahead[:140]})

# AND THE RUN ITSELF CARRIES IT, read end to end: release_run.main() on a tree
# of its own in a temp directory, run_harness.sh's stand-in saying what the
# runner says, one suite red the first time it runs and green the second,
# one red every time, one that moves the tree under its run alone. No browser
# and no server: the loop, the count, the record, the tree check.
import contextlib as _actx, io as _aio, shutil as _ash  # noqa: E402


def _seal_box(batches, stub, files):
    box, side = Path(_atmp.mkdtemp()), Path(_atmp.mkdtemp())
    (box / "harness").mkdir()
    (box / "skribl").mkdir()
    (box / "skribl" / "core.py").write_text('SKRIBL_VERSION = "vT"\n', encoding="utf-8")
    for f in files:
        (box / "harness" / f).write_text("", encoding="utf-8")
    (box / "harness" / "stamp_docs.py").write_text("", encoding="utf-8")
    sh = box / "harness" / "run_harness.sh"
    sh.write_text("#!/bin/sh\nSIDE=" + str(side) + "\nBOX=" + str(box) + "\n" + stub, encoding="utf-8")
    sh.chmod(0o755)
    keep = (_rr.ROOT, _rr.HARNESS, _rr.BATCHES, _rr.preflight, _rr.source_state, sys.argv,
            _rr.ci_faces, _rr.near_budget)
    out = _aio.StringIO()
    try:
        _rr.ROOT, _rr.HARNESS, _rr.BATCHES = box, box / "harness", batches
        _rr.preflight, _rr.source_state = (lambda env=None: []), (lambda: ("clean", []))
        _rr.ci_faces, _rr.near_budget = (lambda: ("sans-serif draws in a stand-in", None)), (lambda: [])
        sys.argv = ["release_run.py", "--state", str(side / "state.json")]
        with _actx.redirect_stdout(out):
            code = _rr.main()
    finally:
        (_rr.ROOT, _rr.HARNESS, _rr.BATCHES, _rr.preflight, _rr.source_state, sys.argv,
         _rr.ci_faces, _rr.near_budget) = keep
    rel, last = box / "harness" / "RELEASE.md", box / "harness" / "LAST-RUN.txt"
    got = (code, out.getvalue(), rel.read_text(encoding="utf-8") if rel.is_file() else "",
           last.read_text(encoding="utf-8") if last.is_file() else "")
    _ash.rmtree(box, ignore_errors=True)
    _ash.rmtree(side, ignore_errors=True)
    return got


_STUB = """for s in "$@"; do case "$s" in
  verify_a.py) echo "  verify_a.py: ok — 2/2 passed" ;;
  verify_b.py) if [ -e "$SIDE/b" ]; then echo "  verify_b.py: ok — 3/3 passed"
    else touch "$SIDE/b"; echo "  [FAIL] b's row"; echo "  verify_b.py: FAIL — exit 1, 2/3 passed"; fi ;;
  verify_c.py) echo "  [FAIL] c's row"; echo "  verify_c.py: FAIL — exit 1, 0/1 passed" ;;
  verify_d.py) echo moved > "$BOX/moved.txt"; echo "  verify_d.py: FAIL — exit 1, 0/1 passed" ;;
esac; done
"""
_sv = _seal_box([["verify_a.py", "verify_b.py"]], _STUB, ["verify_a.py", "verify_b.py"])
check("a seal whose one red is green alone PASSES, counts the green run, and says so on its result line",
      _sv[0] == 0 and "\nPASS — 5 assertions" in _sv[1]
      and "local result     PASS, 1 of its suites red in their batch and green alone (verify_b.py)" in _sv[2]
      and "| `verify_b.py` | red, then green alone | 3/3 passed alone; red in its batch: exit 1, 2/3 passed |" in _sv[2]
      and "  verify_b.py: ok — 3/3 passed alone; red in its batch: exit 1, 2/3 passed" in _sv[3]
      and "suites red, then green alone: 1 (verify_b.py)" in _sv[3]
      and "Failing assertions:" in _sv[2] and "[FAIL] b's row" in _sv[2],
      {"exit": _sv[0], "out": _sv[1][-300:]})
_sv2 = _seal_box([["verify_a.py", "verify_b.py"], ["verify_c.py"]], _STUB,
                 ["verify_a.py", "verify_b.py", "verify_c.py"])
check("a red that is red again alone still FAILS the seal",
      _sv2[0] == 1 and "\nFAIL — " in _sv2[1]
      and "verify_c.py red again alone (batch 2)" in _sv2[2]
      and "  verify_c.py: FAIL — exit 1, 0/1 passed alone; red in its batch: exit 1, 0/1 passed" in _sv2[3],
      {"exit": _sv2[0], "out": _sv2[1][-300:]})
_sv3 = _seal_box([["verify_d.py"]], _STUB, ["verify_d.py"])
check("a tree that moves under a red stops the run before it runs again alone",
      _sv3[0] == 1 and "ABORT: the tree changed before verify_d.py ran again alone" in _sv3[1]
      and "again, alone: verify_d.py" not in _sv3[1],
      {"exit": _sv3[0], "out": _sv3[1][-300:]})

print("\nDOCS — a seal draws in CI's face, and names the suites near their time")
# The v331 seal's fourth start stopped on this box's font (its image prefers
# Inter; CI has none) and its fifth on a suite cut off at its budget, each
# hours in. Both are asked before a run now: release_run.ci_faces() and
# near_budget(), and run_harness.sh leaves Inter out itself.
import os as _fos, shutil as _fsh  # noqa: E402
_fenv = {}
_fline, _fprob = _rr.ci_faces(_fenv, lambda fam: "DejaVu Sans" if _fenv.get("FONTCONFIG_FILE") else "Inter")
check("on a box that prefers Inter, the run leaves it out with the harness's own fontconfig, and says what it draws in",
      _fenv.get("FONTCONFIG_FILE") == str(ROOT / "harness" / "ci-fonts.conf") and _fprob is None
      and _fline.startswith("sans-serif draws in DejaVu Sans"), {"env": _fenv, "line": _fline})
_fenv2, _fenv3 = {"FONTCONFIG_FILE": "/mine.conf"}, {}
_fprob2 = _rr.ci_faces(_fenv2, lambda fam: "Inter")[1]
_fprob3 = _rr.ci_faces(_fenv3, lambda fam: "Liberation Sans")[1]
check("a configuration the caller chose is kept, and refused if it still draws in Inter; a box without Inter is left as it is",
      _fenv2 == {"FONTCONFIG_FILE": "/mine.conf"} and bool(_fprob2) and "Inter" in _fprob2
      and _fenv3 == {} and _fprob3 is None, {"chosen": [_fenv2, _fprob2], "no Inter": [_fenv3, _fprob3]})
# run_harness.sh's own rule, run as bash runs it, with fc-match standing in.
_rh = (ROOT / "harness" / "run_harness.sh").read_text(encoding="utf-8")
_blk = re.search(r'^if \[ -z "\$\{FONTCONFIG_FILE:-\}" \].*?^fi$', _rh, re.M | re.S)
_fbin = Path(_atmp.mkdtemp())


def _rh_faces(says, preset=None):
    (_fbin / "fc-match").write_text(f"#!/bin/sh\nprintf '%s' '{says}'\n", encoding="utf-8")
    (_fbin / "fc-match").chmod(0o755)
    e = {k: v for k, v in _fos.environ.items() if k != "FONTCONFIG_FILE"}
    e.update(PATH=f"{_fbin}:{e.get('PATH', '')}", **({"FONTCONFIG_FILE": preset} if preset else {}))
    return subprocess.run(["bash", "-c", 'ROOT=/r\n' + _blk.group(0) + '\nprintf "%s" "${FONTCONFIG_FILE:-}"'],
                          env=e, capture_output=True, text=True).stdout if _blk else None


_rhf = {"Inter": _rh_faces("Inter"), "DejaVu Sans": _rh_faces("DejaVu Sans"),
        "chosen": _rh_faces("Inter", "/mine.conf")}
check("run_harness.sh leaves Inter out itself, with the same file, and keeps a configuration the caller chose",
      _rhf == {"Inter": "/r/harness/ci-fonts.conf", "DejaVu Sans": "", "chosen": "/mine.conf"}, _rhf)
if _fsh.which("fc-match"):
    _drawn = {f: subprocess.run(["fc-match", "-f", "%{family}", f], capture_output=True, text=True,
                                env=dict(_fos.environ, FONTCONFIG_FILE=str(ROOT / "harness" / "ci-fonts.conf"))
                                ).stdout.strip()
              for f in ("sans-serif", "system-ui", "Inter", "Inter Display", "Segoe UI", "SF Pro Text")}
    check("under harness/ci-fonts.conf no family draws in Inter, whatever this box prefers",
          all(v and not v.startswith("Inter") for v in _drawn.values()), _drawn)
else:
    print("    NOT APPLICABLE (1 assertion): no fc-match here, so no face to read.")
_tight = _rr.near_budget(measured={"verify_a.py": 500, "verify_b.py": 700, "verify_c.py": 470},
                         text='budget=600\n[ "$suite" = "verify_b.py" ] && budget=900\n')
check("the dry run names a suite CI times above 80% of its budget, by its own budget, and only those",
      _tight == [("verify_a.py", 500, 600)], _tight)
_rhd, _rho = _rr.budgets()
check("and reads every budget run_harness.sh gives: its default and each suite's own",
      _rhd == 600 and bool(_rho) and len(_rho) == len(re.findall(r"budget=\d+", _rh)) - 1,
      {"default": _rhd, "own": _rho})
# And the everyday loop draws in the same face: run_parallel.py's main()
# calls ci_faces() before it starts a suite (read from its parsed source, so
# a comment that names the call is not the call).
import ast as _fast  # noqa: E402
_rp_main = next((n for n in _fast.parse((ROOT / "harness" / "run_parallel.py").read_text(encoding="utf-8")).body
                 if isinstance(n, _fast.FunctionDef) and n.name == "main"), None)
_rp_calls = [c for c in (_fast.walk(_rp_main) if _rp_main else [])
             if isinstance(c, _fast.Call) and getattr(c.func, "attr", getattr(c.func, "id", "")) == "ci_faces"]
_rp_first_run = min((c.lineno for c in (_fast.walk(_rp_main) if _rp_main else [])
                     if isinstance(c, _fast.Call) and getattr(c.func, "id", "") == "ThreadPoolExecutor"), default=0)
check("run_parallel.py draws in CI's face too: its main() asks ci_faces() before any suite starts",
      len(_rp_calls) == 1 and 0 < _rp_calls[0].lineno < _rp_first_run,
      {"calls": [c.lineno for c in _rp_calls], "first pool": _rp_first_run})

# --------------------------------------------------------------------------
# AND IT TOOK THE SOURCE STATE LAST. `state` was not a parameter of
# release_status at all, so a run on a dirty tree rendered
#
#     release status   FULL RELEASE PASS
#     source state     DIRTY, --allow-dirty used (...) — NOT A SEALABLE RUN
#
# two lines apart, in that order, strongest label on top. The line underneath
# was right; nobody reads the small print first.
check("MUTATION: a DIRTY tree cannot reach a release pass, however green",
      _rr.release_status(True, [], "dirty").startswith("NOT SEALABLE"),
      _rr.release_status(True, [], "dirty"))
check("MUTATION: nor can a tree whose state could not be established",
      _rr.release_status(True, [], "unknown").startswith("NOT SEALABLE"),
      _rr.release_status(True, [], "unknown"))
# GUARDING THE ACHIEVEMENT, not the defect: the mid-run attestation write is
# the reason source_state distinguishes two kinds of dirt at all, and a seal
# that refused it would be unable to record the H.264 result for its own tree.
check("...but generated-only dirt is the process working, and still seals",
      _rr.release_status(True, [], "generated-only dirty") == "FULL RELEASE PASS",
      _rr.release_status(True, [], "generated-only dirty"))

# A FILE CAN BE IN THE FROZEN HASH AND IN NO COMMIT. tree_hash() walks
# tree_files() — `find . -type f` minus a few prefixes, so: whatever is on
# disk. source_state() asked `git diff --name-only HEAD`, which reports only
# what git TRACKS. An untracked file therefore entered the hash while the
# record said `clean`, and the sealed hash could not be reproduced from the
# commit it names.
#
# DRIVEN ON A CHECKOUT OF ITS OWN, made here in a temporary folder, never by
# writing a file into the repository: a suite that leaves a stray file behind
# when it is interrupted would poison the next seal with the very condition it
# is testing for. It used to inject a phantom into tree_files() of the tree
# the suite runs in, which only means something when that tree is a checkout;
# the v328 auditor ran it from the source zip, which has no .git by design,
# and it went red there (AUD-001). On its own checkout it asks the same in a
# clone and in an unpacked archive, and the archive's own case is asked too.
import shutil as _shutil  # noqa: E402
import tempfile as _tempfile  # noqa: E402

_real_root = _rr.ROOT
_GIT = ["git", "-c", "user.name=verify_docs", "-c", "user.email=verify_docs@invalid",
        "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null"]
_fx = Path(_tempfile.mkdtemp(prefix="skribl-source-state-"))
try:
    (_fx / "checkout").mkdir()
    (_fx / "checkout" / "tracked.txt").write_text("in a commit\n")
    for _cmd in (["init", "-q"], ["add", "tracked.txt"], ["commit", "-q", "-m", "fixture"]):
        subprocess.run(_GIT + _cmd, cwd=_fx / "checkout", check=True, capture_output=True)
    _rr.ROOT = _fx / "checkout"
    _clean_state = _rr.source_state()
    (_fx / "checkout" / "ZZZ-hashed-but-untracked.txt").write_text("in no commit\n")
    _phantom_state, _phantom_paths = _rr.source_state()
    (_fx / "archive").mkdir()
    (_fx / "archive" / "a.txt").write_text("unpacked\n")
    _rr.ROOT = _fx / "archive"
    _archive_state = _rr.source_state()
    (_fx / "checkout" / "nested").mkdir()
    _rr.ROOT = _fx / "checkout" / "nested"
    _nested_state = _rr.source_state()
finally:
    _rr.ROOT = _real_root
    _shutil.rmtree(_fx, ignore_errors=True)
check("a checkout with every file in a commit is clean (the case the next row turns)",
      _clean_state == ("clean", []), str(_clean_state))
check("a file in the frozen hash that no commit records makes the tree DIRTY",
      _phantom_state == "dirty"
      and "ZZZ-hashed-but-untracked.txt" in _phantom_paths,
      f"{_phantom_state} {_phantom_paths[:4]} — the hash covers what is on "
      f"disk, so anything on disk that git does not track has to be named "
      f"here or the record claims a clean tree nobody can rebuild")
check("a folder with no .git (an unpacked archive) is UNKNOWN, never clean, and says why in words",
      _archive_state == ("unknown", ["not a git checkout (an unpacked archive has no .git)"]),
      f"{_archive_state} — git's own usage text was the reason once (AUD-001)")
check("an archive unpacked inside somebody else's checkout is UNKNOWN too, naming it",
      _nested_state[0] == "unknown" and _nested_state[1][0].startswith("not its own checkout"),
      str(_nested_state))
check("...and the fixture left ROOT as it found it", _rr.ROOT is _real_root)

# And the classifier under it: a lane is ATTESTED only on tree-bound evidence.
_att, _pend = _rr.external_coverage("0" * 64, ["verify_postgres.py"])
check("a SKIP_COVERAGE lane with no attestation is PENDING, not attested",
      not _att and len(_pend) == 1 and "postgres" in _pend[0],
      f"attested={_att} pending={_pend}")
_att2, _pend2 = _rr.external_coverage("0" * 64, ["verify_mp4.py"])
check("MUTATION: an MP4 attestation for a DIFFERENT tree is PENDING, not attested",
      not _att2 and len(_pend2) == 1,
      f"attested={_att2} pending={_pend2}")
_att3, _pend3 = _rr.external_coverage("0" * 64, ["verify_nolane.py"])
check("a skip with NO named lane is pending and says so",
      not _att3 and "NOT covered anywhere" in _pend3[0], f"{_pend3}")

# THE POSTGRES LANE IS ATTESTABLE NOW, and this proves the MECHANISM rather
# than the current state of a file. Both fixtures are written OUTSIDE the tree
# and read by absolute path, so nothing here can create, resemble or be
# mistaken for a real attestation — the only file release_run reads for real is
# the one the `postgres` CI job writes.
#
# A green attestation nobody checks is worse than none, so the known-BAD case
# is the one that matters: an attestation naming a DIFFERENT tree must be
# refused. That is the whole reason the tree hash is in the file.
import tempfile as _tf, os as _os

def _att_file(tree, result="PASS"):
    fd, path = _tf.mkstemp(prefix="skribl-att-", suffix=".txt")
    with _os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(f"tree: {tree}\nengine: postgresql\nresult: {result}\n"
                 f"assertions: 41\ngenerated: 2026-01-01T00:00:00Z\n")
    return path

_good = _att_file("a" * 64)
_wrong = _att_file("b" * 64)
_failed = _att_file("a" * 64, result="FAIL")
try:
    check("a PostgreSQL attestation naming THIS tree reads as verified",
          _rr.read_attestation(_good, "a" * 64, "engine", "").startswith(
              "verified on postgresql"),
          _rr.read_attestation(_good, "a" * 64, "engine", ""))
    check("MUTATION: one naming a DIFFERENT tree is STALE, not verified",
          _rr.read_attestation(_wrong, "a" * 64, "engine", "").startswith("STALE"),
          _rr.read_attestation(_wrong, "a" * 64, "engine", "") +
          " — an attestation for another tree is evidence about other code")
    check("MUTATION: one that says FAIL is not verified either",
          _rr.read_attestation(_failed, "a" * 64, "engine", "").startswith("FAILED"),
          _rr.read_attestation(_failed, "a" * 64, "engine", ""))
    # AND THE SAME QUESTION ASKED SO THAT SHIPPING THE FEATURE CANNOT BREAK IT.
    # This first read: "a missing attestation names the job that writes it",
    # asserting postgres_attestation() on a bogus tree starts with NOT
    # VERIFIED. That was only true while NO attestation had ever been carried
    # in — with the file present and naming another tree the honest answer is
    # STALE, so carrying the first postgres attestation is what turned it red.
    # An assertion that can only pass while the work is outstanding is a TODO
    # in a test's clothes; this project has the rule written down and it caught
    # this one on the very next run.
    #
    # The property that actually matters holds in BOTH states: a tree this
    # release did not test must never read as verified.
    _bogus = _rr.postgres_attestation("a" * 64)
    check("a bogus tree never reads as verified on the postgres lane",
          not _bogus.startswith("verified")
          and (_bogus.startswith("STALE") or _bogus.startswith("NOT VERIFIED")),
          _bogus)
    # And the missing-file path is exercised on a path that does not exist,
    # rather than by depending on the real attestation being absent.
    _absent = _rr.read_attestation(_att_file("zzz") + ".missing", "a" * 64,
                                   "engine", "SENTINEL-ADVICE")
    check("a missing attestation says so and hands back the advice that names "
          "the job", _absent.startswith("NOT VERIFIED")
          and "SENTINEL-ADVICE" in _absent, _absent)
    # The advice each reader hands back is a named constant, so this asks
    # whether it names the job WITHOUT depending on the presence of a file.
    check("...and each lane's advice names the CI job that writes its "
          "attestation",
          "postgres" in _rr.PG_ADVICE and "mp4" in _rr.MP4_ADVICE,
          f"{_rr.PG_ADVICE!r} / {_rr.MP4_ADVICE!r}")
    # THE PER-SUITE ROW SAYS WHAT THE HEADER SAYS. An outside audit of v312
    # read `skip | the psycopg driver is not installed` in the table, filed both
    # external lanes as release gaps, and withdrew them on re-reading the
    # header that called both verified. The row is driven here through the
    # same fixtures: an attested lane's row names the attestation, and one for
    # another tree must not borrow that wording.
    _saved = dict(_rr.LANE_READERS)
    try:
        _rr.LANE_READERS["verify_postgres.py"] = (
            lambda f: _rr.read_attestation(_good, f, "engine", ""), "FIXTURE")
        _row_ok = _rr.skip_row_detail("verify_postgres.py", "LOCAL", "a" * 64)
        _rr.LANE_READERS["verify_postgres.py"] = (
            lambda f: _rr.read_attestation(_wrong, f, "engine", ""), "FIXTURE")
        _row_stale = _rr.skip_row_detail("verify_postgres.py", "LOCAL", "a" * 64)
    finally:
        _rr.LANE_READERS.clear()
        _rr.LANE_READERS.update(_saved)
    check("a skipped suite whose lane is attested says so IN ITS ROW, naming "
          "the file and keeping the local reason",
          "externally attested for the tested tree: verified on postgresql"
          in _row_ok and "FIXTURE" in _row_ok and "LOCAL" in _row_ok, _row_ok)
    check("MUTATION: a row whose attestation names another tree says NOT "
          "attested, never attested",
          "NOT attested" in _row_stale and "externally attested"
          not in _row_stale, _row_stale)
    check("every lane SKIP_COVERAGE names has a reader in LANE_READERS, so no "
          "attested lane can render as a bare skip",
          set(_rr.SKIP_COVERAGE) <= set(_rr.LANE_READERS),
          f"{sorted(set(_rr.SKIP_COVERAGE) - set(_rr.LANE_READERS))}")
finally:
    for _p in (_good, _wrong, _failed):
        try:
            _os.unlink(_p)
        except OSError:
            pass

# And the consequence: with BOTH mandatory lanes attested there is nothing
# pending, so FULL RELEASE PASS is reachable by evidence rather than
# unreachable by construction. It was the second that three reviews objected
# to — `LOCAL PASS` was truthful, and no amount of green could ever improve it.
# A RESUMED RUN MUST REPORT THE WORKING TREE, NOT A DICT. release_run reused
# the name `state` for the checkpoint it loads on resume, 120 lines after the
# same name held the working-tree state RELEASE.md reports — so every resumed
# run rendered `source state unknown (README.md)`, naming a file as if it were
# a reason. Uninterrupted runs never touched the resume path, so it hid until a
# release had to seal in budgeted slices.
#
# Asserted on the SHAPE the renderer depends on, which is what actually broke:
# source_state's first element is one of the four strings the render tests for,
# and its second is a list. A dict there is the defect.
_sstate, _spaths = _rr.source_state()
check("source_state returns one of the states RELEASE.md knows how to render",
      _sstate in {"clean", "generated-only dirty", "dirty", "unknown"},
      f"{_sstate!r} — anything else falls through the render's conditional "
      f"chain to the unknown branch and prints whatever paths happens to hold")
check("...and a list of paths beside it, never a checkpoint",
      isinstance(_spaths, list)
      and all(isinstance(x, str) for x in _spaths), repr(_spaths)[:120])
# MUTATION: the exact shape the resume path used to leave behind.
_render = (lambda st, ps: "clean" if st == "clean" else
           f"{st} ({', '.join(ps)})" if st == "generated-only dirty" else
           "DIRTY" if st == "dirty" else
           f"unknown ({ps[0] if ps else 'git did not answer'})")
check("MUTATION: a non-string state renders as a bare filename, which is the "
      "false line this guards",
      _render({"frozen": "x"}, ["README.md"]) == "unknown (README.md)",
      "if this stops reproducing, the render changed and the guard above needs "
      "restating against the new one")

check("with every mandatory lane attested, the headline can reach FULL "
      "RELEASE PASS", _rr.release_status(True, [], "clean") == "FULL RELEASE PASS")
check("...and both mandatory lanes now have a reader, so neither is merely "
      "CLAIMED", set(_rr.SKIP_COVERAGE) == {"verify_mp4.py", "verify_postgres.py"},
      f"{sorted(_rr.SKIP_COVERAGE)} — a lane added here without an attestation "
      f"reader is counted as claimed, not covered")

print("\nDOCS — CI cannot report a green run that tested nothing")
# Both CI jobs invoked ./harness/run_harness.sh with NO arguments. The suite loop
# ran zero times and the script printed "PASS — every requested suite exited 0"
# and exited 0, because every one of the zero requested suites did pass. A green
# job that tested nothing, under a comment claiming CI runs the full harness.
_runner = (ROOT / "harness" / "run_harness.sh").read_text(encoding="utf-8")
check("a bare invocation defaults to every suite",
      'set -- verify_*.py' in _runner,
      "no zero-argument default — an empty run would report PASS")
check("and an empty suite list is refused rather than reported",
      "refusing to report a" in _runner)

_wf = ROOT / ".github" / "workflows" / "harness.yml"
if _wf.is_file():
    _y = _wf.read_text(encoding="utf-8")
    # Every harness invocation in CI must either name suites or rely on a
    # default that is now guaranteed to be non-empty.
    check("the CI workflow still invokes the harness",
          "run_harness.sh" in _y)
    check("the workflow does not claim a full run it cannot deliver",
          ("set -- verify_*.py" in _runner) or ("verify_" in _y),
          "CI runs the runner bare and the runner has no default")

print("\nDOCS — the archive-verification command states the real file count")
# This number is the FIRST thing a new session runs, so when it is wrong the
# session opens by disbelieving the archive. It had drifted to 110 against a
# manifest of 121 — the file-count check above only reads README and
# ARCHIVE-README and only matches the phrase "covers all N files", so the
# `# expect N` comment on the verify command was covered by nothing.
# Matched off the command itself rather than a bare "expect N" so that prose
# elsewhere cannot accidentally satisfy or trip it.
_sums = ROOT / "SHA256SUMS"
if _sums.is_file():
    _actual = len(re.findall(r"^[0-9a-f]{64}\s", _sums.read_text(encoding="utf-8"), re.M))
    for _doc in sorted(ROOT.rglob("*.md")):
        if not _doc.is_file() or ".git" in _doc.parts:
            continue
        _claims = [int(n) for n in re.findall(
            r"sha256sum -c SHA256SUMS[^\n]*?expect (\d+)",
            _doc.read_text(encoding="utf-8"))]
        if not _claims:
            continue
        _bad = [n for n in _claims if n != _actual]
        check(f"{_doc.relative_to(ROOT)}: the verify command expects the real count",
              not _bad,
              f"tells the reader to expect {_bad}, manifest has {_actual} — "
              "a wrong number here makes a sound archive look tampered with")

print("\nDOCS — the dependency lock covers every requirement")
req = (ROOT / "requirements.txt")
lock = (ROOT / "constraints.txt")
if req.is_file() and lock.is_file():
    def norm(n):
        return re.sub(r"[-_.]+", "-", n).lower()
    wanted = {norm(re.split(r"[<>=\[]", l.strip())[0])
              for l in req.read_text(encoding="utf-8").splitlines()
              if l.strip() and not l.startswith("#")}
    locked = {norm(m) for m in re.findall(r"^([A-Za-z][A-Za-z0-9_.-]*)==",
                                          lock.read_text(encoding="utf-8"), re.M)}
    absent = sorted(wanted - locked)
    check("every requirement appears in the pinned lockfile", not absent,
          ", ".join(absent) + "  — a strict hashed install would omit it")

    # AND THE RUNNING ENVIRONMENT IS THE LOCKED ONE. The check above proves the
    # lock COVERS every requirement; nothing proved the interpreter running this
    # harness had actually installed from it. requirements.txt carries ranges
    # (Flask>=3.0,<4.0), constraints.txt carries the hashes, and `pip install -r
    # requirements.txt` satisfies the first while ignoring the second.
    #
    # It had already happened and no one could see it: the v284 seal recorded
    # SQLAlchemy 2.0.52 in harness/LAST-RUN.txt while constraints.txt pinned
    # 2.0.51. Sealed evidence produced on dependencies the lock does not name
    # describes a configuration nobody deploys — the same argument that pins the
    # interpreter twenty lines above, which was written after Render built on
    # 3.14 against a cp312 lock.
    #
    # Only packages that ARE installed are compared, so a source-only run in a
    # bare environment is not failed for what it never needed.
    try:
        from importlib.metadata import version as _ver, PackageNotFoundError
    except Exception:
        _ver = None
    if _ver is not None:
        _pins = dict((norm(m), v) for m, v in re.findall(
            r"^([A-Za-z][A-Za-z0-9_.-]*)==([^\s\\]+)",
            lock.read_text(encoding="utf-8"), re.M))
        _drift, _seen = [], 0
        for _name, _want in sorted(_pins.items()):
            try:
                _got = _ver(_name)
            except Exception:
                continue
            _seen += 1
            if _got != _want:
                _drift.append(f"{_name} {_got} installed, lock says {_want}")
        check("the installed packages are the ones constraints.txt pins",
              not _drift,
              "; ".join(_drift[:4]) + f"  — evidence produced on unlocked "
              f"dependencies describes a configuration nobody deploys "
              f"({_seen} locked packages present)")
    check("the lockfile documents the install command that actually works",
          "--require-hashes" in lock.read_text(encoding="utf-8"))

# ---------------------------------------------------------------------------
# v212 — a one-batch run cannot overwrite release-wide evidence.
#
# release_run.py drives run_harness.sh ONE BATCH AT A TIME, so the record left
# behind describes only the final batch; it already rewrites LAST-RUN.txt to
# cover every batch and re-stamps. That holds only while the release run is the
# LAST harness invocation. A bare `run_harness.sh verify_docs.py` afterwards
# rewrites LAST-RUN.txt and re-stamps from it — observed at the v212 seal,
# publishing "36 assertions across 1 suites" beside a RELEASE.md recording 2400
# across 61, on the same tree.
#
# That is WORSE than a hand-typed number: it is machine-generated, so it carries
# the authority this project grants generated figures, and it is wrong. The
# generated-not-typed rule assumes ONE generator; there are two, and they can
# disagree. stamp_docs.py now refuses a stamp that would narrow the record for
# the same tree.
#
# RUN IN AN ISOLATED TEMP ROOT, and this is the load-bearing detail. The first
# version of this pin drove the REAL stamp_docs against the REAL files, and it
# could not work: stamp_docs resolves ROOT from __file__, so it read the live
# RELEASE.md — which, DURING a release run, describes the PREVIOUS tree, because
# release_run.py writes RELEASE.md at the end. The guard correctly declines to
# gate on a record for a different tree, so there would be nothing to refuse and
# the assertion would fail inside the very run that seals the archive. It also
# restored "the real record" from disk, which at that moment WAS the damaged
# narrow one. Copying the script into a temp ROOT with fabricated inputs makes
# the pin independent of both.
print("\nDOCS — a single batch cannot narrow release-wide evidence")
import shutil as _shutil, subprocess as _sub, tempfile as _tf

def _fake_root(tmp, assertions, rel_assertions, tree="a1b2c3d4e5f6" + "0" * 52):
    """A minimal tree: the real stamp_docs.py, a fabricated run and release."""
    (tmp / "harness").mkdir(parents=True, exist_ok=True)
    _shutil.copy(ROOT / "harness" / "stamp_docs.py", tmp / "harness" / "stamp_docs.py")
    (tmp / "harness" / "LAST-RUN.txt").write_text("\n".join([
        "================ RUN CONTEXT ================",
        f"Tree SHA-256            : {tree}",
        "SKRIBL_VERSION          : v212",
        "DATABASE_URL class      : sqlite",
        "============================================",
        "",
        "================ AGGREGATE (machine-generated) ================",
        "suites requested : 1",
        f"  verify_probe.py: ok — {assertions}/{assertions} passed",
        f"assertions passed: {assertions}   (skipped suites contribute 0)",
        "suites skipped   : 0",
        "suites with problems: 0",
        "",
    ]))
    (tmp / "harness" / "RELEASE.md").write_text(
        "# Release evidence\n\n"
        "    result           PASS\n"
        f"    tested tree hash {tree}\n"
        "    suites on disk   61\n"
        "    suites reported  61\n"
        f"    assertions       {rel_assertions}\n"
        "    skipped          0\n")
    doc = tmp / "README.md"
    doc.write_text("# x\n\n" + BEGIN + "\nPLACEHOLDER\n" + END + "\n")
    return doc

def _run_stamp(tmp):
    return _sub.run([sys.executable, str(tmp / "harness" / "stamp_docs.py")],
                    capture_output=True, text=True, cwd=str(tmp))

with _tf.TemporaryDirectory() as _td:
    # (a) narrower than the release record on the SAME tree -> refuse
    _t = Path(_td) / "narrow"
    _doc = _fake_root(_t, assertions=3, rel_assertions=2400)
    _before = _doc.read_text(encoding="utf-8")
    _r = _run_stamp(_t)
    check("stamp_docs.py REFUSES to stamp a record narrower than "
          "RELEASE.md on the same tree",
          _r.returncode != 0 and "REFUSED" in (_r.stdout + _r.stderr),
          f"exit {_r.returncode}")
    check("...and it left the stamped stanza untouched "
          "(refusing loudly then writing anyway would pass on exit code alone)",
          _doc.read_text(encoding="utf-8") == _before,
          "unchanged" if _doc.read_text(encoding="utf-8") == _before else "REWRITTEN")

    # (b) NEGATIVE CONTROL: the release-wide record itself must still stamp, or
    # the guard is just a script that never works.
    _t2 = Path(_td) / "wide"
    _doc2 = _fake_root(_t2, assertions=2400, rel_assertions=2400)
    _r2 = _run_stamp(_t2)
    check("...and a release-wide record DOES stamp "
          "(the guard blocks narrowing, not stamping)",
          _r2.returncode == 0 and "2400" in _doc2.read_text(encoding="utf-8"),
          f"exit {_r2.returncode}")

    # (c) A DIFFERENT tree must not gate at all: a release record for some other
    # tree says nothing about this run, and gating on it would wedge the next
    # build — which is exactly the state the real tree is in mid-release.
    _t3 = Path(_td) / "othertree"
    _doc3 = _fake_root(_t3, assertions=3, rel_assertions=2400)
    (_t3 / "harness" / "RELEASE.md").write_text(
        (_t3 / "harness" / "RELEASE.md").read_text().replace("a1b2c3d4e5f6", "999999999999"))
    _r3 = _run_stamp(_t3)
    check("...and a RELEASE.md for a DIFFERENT tree does not gate the stamp",
          _r3.returncode == 0,
          f"exit {_r3.returncode}: {(_r3.stdout or _r3.stderr).strip().splitlines()[:1]}")


# --- v225: a documented skip must name a lane that really exists -------------
# release_run.SKIP_COVERAGE lets RELEASE.md say "this skip is covered by the
# `mp4` CI job". That sentence is worth exactly as much as the job's existence,
# so the job name is checked against the workflow rather than trusted. The v224
# outside review filed the MP4 skip as an open gap while the lane that closes it
# was shipping inside the archive it reviewed — the lane was real and the
# evidence never mentioned it.
print("\nDOCS — every claimed skip-coverage lane exists in the workflow")
_wf = ROOT / ".github" / "workflows" / "harness.yml"
check("the CI workflow is in the tree", _wf.is_file(), str(_wf.relative_to(ROOT)))
if _wf.is_file():
    _wf_text = _wf.read_text(encoding="utf-8")
    sys.path.insert(0, str(ROOT / "harness"))
    import release_run as _rr
    check("some skip actually claims coverage", bool(_rr.SKIP_COVERAGE),
          "an empty table would make every assertion below vacuous")
    for _suite, _job in sorted(_rr.SKIP_COVERAGE.items()):
        check(f"the '{_job}' job exists for {_suite}",
              re.search(r"^  %s:$" % re.escape(_job), _wf_text, re.M) is not None,
              "claimed in release_run.SKIP_COVERAGE")
        check(f"...and the '{_job}' job actually runs {_suite}",
              _suite in _wf_text,
              "a job that never invokes the suite covers nothing")
    check("the mp4 lane FAILS on a skip rather than reporting green",
          "MP4 suite SKIPPED on the job that exists to run it" in _wf_text,
          "a lane that tolerates the skip it exists to prevent is not a lane")
    # THE FIREFOX LANE, read as its own block: it runs the smoke, after a
    # merge only, and a skip fails it -- the build container has no Firefox,
    # so this job is the only place the smoke runs at all.
    _ffb = re.search(r"^  firefox:\n((?:    .*\n|\s*\n)+)", _wf_text, re.M)
    _ffb = _ffb.group(1) if _ffb else ""
    check("the firefox lane runs harness/firefox_smoke.py after a merge, and FAILS on a skip",
          "run_harness.sh firefox_smoke.py" in _ffb and "github.event_name != 'pull_request'" in _ffb
          and "Firefox smoke SKIPPED on the job that exists to run it" in _ffb
          and (ROOT / "harness" / "firefox_smoke.py").is_file(),
          "no firefox job, or one that runs on pull requests, runs no smoke, or lets a skip pass")
    # THE WEBKIT LANE, the same three things (after v328, the owner's yes).
    _wkb = re.search(r"^  webkit:\n((?:    .*\n|\s*\n)+)", _wf_text, re.M)
    _wkb = _wkb.group(1) if _wkb else ""
    check("the webkit lane runs harness/webkit_smoke.py after a merge, and FAILS on a skip",
          "run_harness.sh webkit_smoke.py" in _wkb and "github.event_name != 'pull_request'" in _wkb
          and "WebKit smoke SKIPPED on the job that exists to run it" in _wkb
          and (ROOT / "harness" / "webkit_smoke.py").is_file(),
          "no webkit job, or one that runs on pull requests, runs no smoke, or lets a skip pass")
    # SUPERSEDED PUSHES SHOULD NOT KEEP RUNNING. Three jobs of 20-30 minutes
    # started on every push; without a concurrency group the runs finished
    # anyway, against commits nobody would merge. This comment used to open
    # "THE MINUTES ARE A FINITE RESOURCE AND THIS PROJECT EXHAUSTED THEM",
    # which is not true of a public repository on standard runners — see the
    # gate at the foot of this file. The stanza is still worth pinning: a
    # superseded run occupies a runner and delays the one that matters, and
    # the symptom (runs dying in a second with 404 logs) looks nothing like
    # its cause.
    check("superseded pull-request runs are cancelled rather than left running",
          re.search(r"^concurrency:$", _wf_text, re.M) is not None
          and "cancel-in-progress:" in _wf_text,
          "no concurrency group — every push leaves the previous three jobs running")
    check("...and main's runs are NOT cancelled, so each shipped commit keeps "
          "its own verification record",
          "github.event_name == 'pull_request'" in _wf_text,
          "a flat cancel-in-progress: true would drop the run for a commit that "
          "shipped when the next one lands on top of it")
    check("a suite claiming coverage is not itself missing from disk",
          all((ROOT / "harness" / s).is_file() for s in _rr.SKIP_COVERAGE))

    # UBUNTU'S ARCHIVE BEFORE EVERY BROWSER (Dec 10, MST). GitHub's
    # ubuntu-26.04 image 20261207.23.1 came up with apt pointed at
    # packages.microsoft.com alone, and `playwright install --with-deps` found
    # none of a browser's libraries: main red after #1283 (sqlite 2/8) and
    # after #1284 (the WebKit lane) before a suite ran. Every job that installs
    # a browser runs harness/ci-apt-sources.sh first, read here off the
    # workflow; and the script itself, run against apt setups of its own in a
    # temp directory (its outside things are all pointed there), leaves a good
    # one alone and puts the archive into a bad one, and never fails the job.
    print("\nDOCS — every browser install in CI first puts back Ubuntu's archive if the image left it out")
    _apt_sh = ROOT / "harness" / "ci-apt-sources.sh"
    _jobs = re.findall(r"^  ([a-z0-9-]+):\n((?:    .*\n|\s*\n)+)", _wf_text, re.M)
    _installs = [(j, b) for j, b in _jobs if "playwright install --with-deps" in b]
    _unguarded = [j for j, b in _installs
                  if not (0 <= b.find("run: bash harness/ci-apt-sources.sh")
                          < b.find("playwright install --with-deps"))]
    check(f"each of the {len(_installs)} jobs that installs a browser runs harness/ci-apt-sources.sh before it",
          _apt_sh.is_file() and len(_installs) >= 6 and not _unguarded,
          f"no script, or not before the install in: {_unguarded}")

    def _apt_case(sources, apt_rc=0):
        """The script on one apt setup: (exit code, output, what it wrote, apt's calls)."""
        box = Path(_tf.mkdtemp(prefix="ciapt-"))
        try:
            etc = box / "apt"
            (etc / "sources.list.d").mkdir(parents=True)
            for name, text in sources.items():
                (etc / name).write_text(text)
            (box / "os-release").write_text("NAME=\"Ubuntu\"\nVERSION_CODENAME=resolute\n")
            (box / "keyring").write_text("")
            stub = box / "apt-get"
            stub.write_text(f"#!/bin/sh\necho \"$@\" >> '{box}/apt.log'\nexit {apt_rc}\n")
            stub.chmod(0o755)
            env = dict(_os.environ, APT_ETC=str(etc), OS_RELEASE=str(box / "os-release"),
                       KEYRING=str(box / "keyring"), SUDO="", APT_GET=str(stub), DPKG_ARCH="amd64",
                       ImageOS="ubuntu26", ImageVersion="20261207.23.1")
            r = _sub.run(["bash", str(_apt_sh)], env=env, capture_output=True, text=True, timeout=60)
            wrote = etc / "sources.list.d" / "ci-ubuntu-archive.sources"
            log = box / "apt.log"
            return (r.returncode, r.stdout + r.stderr, wrote.read_text() if wrote.is_file() else None,
                    log.read_text().split("\n")[:-1] if log.is_file() else [])
        finally:
            _shutil.rmtree(box, ignore_errors=True)

    _ms = ("deb [arch=amd64,arm64,armhf signed-by=/usr/share/keyrings/microsoft-prod.gpg] "
           "https://packages.microsoft.com/ubuntu/26.04/prod resolute main\n")
    if _apt_sh.is_file():
        # The good image (20261129.15.1): deb822 through GitHub's mirror list.
        _good = _apt_case({"sources.list.d/ubuntu.sources":
                           "Types: deb\nURIs: mirror+file:/etc/apt/apt-mirrors.txt\n"
                           "Suites: resolute resolute-updates resolute-backports\n"
                           "Components: main universe restricted multiverse\n",
                           "sources.list.d/microsoft-prod.list": _ms})
        check("where apt has Ubuntu's archive (the good image's mirror list) it changes nothing",
              _good[0] == 0 and _good[2] is None and _good[3] == [], f"{_good[0]}, {_good[1][-300:]}")
        # The bad image (20261207.23.1): Microsoft's alone; its path says ubuntu.
        _bad = _apt_case({"sources.list.d/microsoft-prod.list": _ms})
        _w = _bad[2] or ""
        check("where apt has Microsoft's alone it writes the archive for the release, updates apt once and says so",
              _bad[0] == 0 and _bad[3] == ["update -q"]
              and "URIs: http://archive.ubuntu.com/ubuntu/\nSuites: resolute resolute-updates resolute-backports\n" in _w
              and "URIs: http://security.ubuntu.com/ubuntu/\nSuites: resolute-security\n" in _w
              and "::warning title=apt has no Ubuntu archive::ubuntu26 20261207.23.1" in _bad[1],
              f"{_bad[0]}, apt {_bad[3]}, wrote {_w[:200]!r}")
        # Turned off, commented out, or another release is no archive.
        _off = [_apt_case({"sources.list.d/ubuntu.sources":
                           "Types: deb\nURIs: http://archive.ubuntu.com/ubuntu/\nSuites: resolute\n"
                           "Components: main\nEnabled: no\n"}),
                _apt_case({"sources.list": "# deb http://archive.ubuntu.com/ubuntu/ resolute main\n"}),
                _apt_case({"sources.list": "deb http://archive.ubuntu.com/ubuntu/ noble main\n"})]
        check("an archive turned off, commented out, or for another release is no archive",
              all(c[2] is not None for c in _off), [c[2] is not None for c in _off])
        # It never fails a job: apt's update failing leaves the exit 0.
        _sick = _apt_case({"sources.list.d/microsoft-prod.list": _ms}, apt_rc=100)
        check("and it never fails the job itself: apt's update failing still exits 0",
              _sick[0] == 0 and _sick[3] == ["update -q"], f"{_sick[0]}, {_sick[1][-200:]}")


# --- v225: capability claims, not just counts --------------------------------
# WHY THIS SECTION EXISTS, and it is the most useful thing in this file.
#
# Everything above checks facts that go stale NUMERICALLY — a suite count, a
# file count, an assertion total, a tree hash, a version string. Every one of
# those is a number typed once and checked never, and catching them is why this
# suite was written.
#
# It cannot catch a SENTENCE. The v224 outside review found that
# FOR-THE-REVIEWER.md still called durable drafts and pointer identity
# "NOT deferrable prerequisites" two releases after both shipped, that
# DESIGN-DIRECTION.md stated the draft problem as current, and that
# START-HERE.md said Pad's autosave "holds strokes but not media bytes" seven
# hundred lines above its own paragraph explaining that the bytes go to
# IndexedDB. A 3,328-assertion harness did not notice, because not one of those
# is a number.
#
# It cost more than embarrassment: the reviewer read a stale docstring in
# models.py claiming the database limiter was "NOT yet verified on PostgreSQL
# across processes" and filed a MEDIUM finding asking for a test that
# verify_postgres.py has been running for releases — four gunicorn worker
# PROCESSES, twelve barrier-released requests, quota two, no over-admission and
# no under-admission. Stale prose does not merely mislead a reader; it spends a
# reviewer's attention on work already done.
#
# THE RULE. Each entry below pairs a capability with the artifact that PROVES it
# shipped, and with the phrasings that would only appear if it had not. When the
# proof holds, no current-facing document may deny it.
#
# WHAT THIS DOES NOT DO, said plainly because overclaiming here would be the
# same sin. It catches denials it has PATTERNS for. A newly-invented stale
# sentence about some other capability sails through exactly as before. This is
# a ratchet over the claims that have actually rotted, not a semantic
# understanding of the prose — adding a capability means adding an entry, and
# nothing but this comment says so.
print("\nDOCS — a shipped capability may not be described as unshipped")

# Documents that describe the CURRENT state and are read as guidance.
# FOR-THE-REVIEWER.md and HANDOFF-NEXT-SESSION.md were on this list until the
# v263 cleanup retired both files (each described a seal thirty-odd versions
# stale); the list names what exists, not what used to.
CURRENT_DOCS = ["START-HERE.md", "DESIGN-DIRECTION.md",
                "README.md", "ARCHIVE-README.md",
                "FUTURE.md", "docs/INTEGRATION.md",
                "docs/SESSION-CONTEXT.md"]
# Never scanned: a changelog SHOULD say "before v222 the bytes were lost", and a
# review response should record what was true at the time. Their whole job is to
# state a superseded fact accurately.
#
# A current-facing document may still carry one, if it says so. A line is exempt
# when it or the six lines above it carry an explicit marker — which is how
# docs/HANDOFF.md keeps its v105 media paragraph verbatim under a "BOTH
# SENTENCES ABOVE ARE SUPERSEDED" note.
# Deliberately a SMALL CLOSED LIST of explicit markers, not a general notion of
# past tense. Every entry is an escape hatch, so adding one is a decision: it
# must be a phrase a writer uses to say "the following is a quotation of, or a
# statement about, something that is no longer true". "requirement, as written"
# is how DESIGN-DIRECTION.md keeps a superseded brief verbatim beside what
# shipped, which is worth more than deleting it.
EXEMPT = re.compile(r"SUPERSEDED|\(history\)|\(historical|historical from here|"
                    r"was DECLARED|used to (say|read|be|end|state|claim)|no longer|"
                    r"requirement, as written|"
                    r"until v\d|before v\d|as of v\d", re.I)


# ...AND THE SAME DISCIPLINE FOR A CLAIM THAT IS NOT A NUMBER: what CI costs.
#
# v280. Two of this release's findings were stale statements sitting in SOURCE
# COMMENTS rather than in documents, where nothing looks: 22 lines above the
# delete routes still calling the v278 identity gate "the whole design", and
# the header of .github/workflows/harness.yml recording a day of heavy CI as
# having "burned the entire monthly Actions allowance". The v279 staleness
# sweep read every .md and found neither, which is the argument for gating a
# claim rather than trusting a sweep.
#
# THE INVARIANT IS CHECKABLE OFFLINE AND THAT IS THE WHOLE POINT. Whether
# Actions bills this repository depends on two facts: the repository's
# visibility, which needs the network, and the runner labels, which do not.
# So this asserts the half that can be proved from the tree — if every job
# runs on a STANDARD GitHub-hosted runner, then nothing current may describe
# this project's Actions minutes as a finite or billed resource. Should the
# project ever move to a larger runner, the claim becomes sayable again and
# this gate steps out of the way on its own, which is the behaviour a rule
# about cost should have.
_STANDARD_RUNNER = re.compile(
    r"^\s*runs-on:\s*(ubuntu|windows|macos)-(latest|\d+\.\d+|\d+)\s*$", re.M)
_ANY_RUNNER = re.compile(r"^\s*runs-on:", re.M)
_wf_dir = ROOT / ".github" / "workflows"
_wf_all = "\n".join(f.read_text(encoding="utf-8")
                    for f in sorted(_wf_dir.glob("*.yml"))) if _wf_dir.is_dir() else ""
_all_runners = len(_ANY_RUNNER.findall(_wf_all))
_std_runners = len(_STANDARD_RUNNER.findall(_wf_all))
_all_standard = _all_runners > 0 and _all_runners == _std_runners

# A small closed list of phrasings that ASSERT metered minutes, in the same
# spirit as EXEMPT below: each entry is a way a writer says "this costs us",
# not a general notion of talking about money. A sentence may mention an
# allowance while denying there is one — the corrections in WORKING-AGREEMENTS.md do
# exactly that — so the exemption window applies here too.
_COST_CLAIM = re.compile(
    r"monthly Actions allowance|metered Actions minutes|"
    r"Actions minutes (are|were) (finite|metered|limited)|"
    r"minutes are a finite resource", re.I)

if _all_standard:
    _cost_hits = []
    for rel in ["WORKING-AGREEMENTS.md", ".github/workflows/harness.yml"] + \
               [str(d.relative_to(ROOT)) for d in _current]:
        f = ROOT / rel
        if not f.is_file():
            continue
        lines = f.read_text(encoding="utf-8").splitlines()
        for n, line in enumerate(lines):
            if not _COST_CLAIM.search(line):
                continue
            # The same six-line window the denial checks use: a quotation of a
            # retired claim, marked as one, stays sayable.
            window = "\n".join(lines[max(0, n - 6):n + 1])
            if EXEMPT.search(window):
                continue
            _cost_hits.append(f"{rel}:{n + 1}")
    check("nothing current claims CI minutes are metered while every runner "
          "is standard", not _cost_hits,
          ", ".join(_cost_hits) + f" — all {_all_runners} job(s) run on "
          "standard GitHub-hosted runners, which are free on a public "
          "repository; mark the line superseded if it is quoting history")
else:
    check("the runner audit ran", True,
          f"{_all_runners - _std_runners} non-standard runner(s) — a cost "
          "claim is sayable again, so the check above stands down")

# WORKING-AGREEMENTS.md has always said "no doc may hand-type a tree hash or an
# assertion count outside the generated stanza". The tree-hash half was
# enforced below; the assertion-count half never was, and the audit found
# THIRTY-SIX typed per-suite counts across six files with TWENTY-EIGHT of them
# stale. harness/README.md carried seventeen in a code block — invisible to a
# prose-scoped check — including verify_ux.py written as 24 against an actual
# 330. A wrong number under the harness's own name is worse than no number.
#
# Scoped to documents that describe the present. A changelog SHOULD say what a
# suite counted at the release it documents, so DECISIONS.md, docs/HANDOFF.md
# and docs/REFACTOR-v132.md are not scanned, and a dated line here is exempt by
# the same six-line window _denials uses — that is how START-HERE keeps its
# "Measured at v214" suite-splitting table verbatim.
_COUNTED = re.compile(r"(verify_\w+\.py)[^\n]{0,40}?\b(\d{1,4})\s*assertion"
                      r"|\b(\d{1,4})\s*assertion[^\n]{0,40}?(verify_\w+\.py)"
                      r"|python3?\s+(verify_\w+\.py)\s+#\s*(\d{1,4})\b")
_DATED = re.compile(r"measured at v\d|as of v\d|at v\d{2,}|until v\d|before v\d|"
                    r"SUPERSEDED|\(historical|used to", re.I)
_typed_counts = []
for rel in list(CURRENT_DOCS) + ["harness/README.md"]:
    doc = ROOT / rel
    if not doc.is_file():
        continue
    body = doc.read_text(encoding="utf-8")
    # Blank the stanza rather than deleting it: re.sub removes its LINES too, and
    # every line number reported after that point is then wrong. The first run of
    # this check pointed at a section heading forty lines from the real offender.
    body = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END),
                  lambda m: "\n" * m.group(0).count("\n"), body, flags=re.S)
    lines = body.splitlines()
    for i, line in enumerate(lines):
        m = _COUNTED.search(line)
        if not m:
            continue
        if _DATED.search("\n".join(lines[max(0, i - 6):i + 1])):
            continue
        suite = m.group(1) or m.group(4) or m.group(5)
        _typed_counts.append(f"{rel}:{i + 1} {suite}")
check("no current doc hand-types a per-suite assertion count",
      not _typed_counts,
      ", ".join(_typed_counts[:4])
      + (f" (+{len(_typed_counts) - 4} more)" if len(_typed_counts) > 4 else "")
      + " — harness/RELEASE.md carries every count, generated by the run")


# (label, proof, denial patterns, extra files to scan beyond CURRENT_DOCS)
#
# The `extra` column exists because the v224 reviewer's false finding did not
# come from a document at all — it came from a docstring in skribl/models.py.
# A capability claim is release-critical wherever it is written down, and code
# comments are read more literally than prose, not less. Only the claim that
# names a file scans it, so validation.py can keep saying (truthfully) that
# compressed-audio duration is bounded by bytes alone.
CLAIMS = [
    ("durable media drafts",
     ("harness/verify_drafts.py", r"bytes are in the draft store"),
     [r"autosave[^.\n]{0,60}but not media bytes",
      r"strokes but not media bytes",
      r"localStorage cannot hold them",
      r"drops media when the quota",
      r"durable drafts[^.\n]{0,80}(prerequisite|not deferrable)"]),
    ("pointer identity / contact ownership",
     ("skribl/static/lib/eventpoint.js", r"targetTouches"),
     [r"Migrate to Pointer Events",
      r"pointer identity[^.\n]{0,60}(prerequisite|not deferrable|still open)",
      # And these missed START-HERE's known-open 5, which called the
      # touches[0] lead "UNTESTED" for the several releases after v264 tested,
      # measured and fixed it. A session read that entry and went looking for a
      # bug that was already closed. Name the MECHANISM, not the conclusion.
      r"touches\[0\].{0,240}\b(untested|unverified|never tested)\b",
      r"\bgetPos\b.{0,240}\b(untested|unverified)\b"]),
    ("PostgreSQL cross-process rate limiting",
     ("harness/verify_postgres.py", r"no OVER-admission"),
     [r"NOT yet verified on PostgreSQL across processes",
      r"not[^.\n]{0,30}verified[^.\n]{0,40}across processes",
      # The two above missed START-HERE's known-open 4, which read
      # "PostgreSQL is UNVERIFIED, not passing" for the several releases AFTER
      # the suite started passing. Neither pattern contains the word the writer
      # actually reached for. Match the CAPABILITY plus a denial word near it,
      # rather than one remembered phrasing.
      r"postgres\w*[^.]{0,60}\b(unverified|not passing|never (?:run|passed))\b",
      r"\b(unverified|not passing)\b[^.]{0,60}postgres"],
     ["skribl/models.py", "skribl/ratelimit.py"]),
    ("media resource limits (dimensions, WAV duration)",
     ("harness/verify_medialimits.py", r"MAX_IMAGE_PIXELS"),
     [r"(dimensions and duration|duration and dimensions)[^.\n]{0,60}\bNOT\b"]),
    ("the feed_filter seam",
     ("harness/verify_hostseams.py", r"set_feed_filter|feed_filter"),
     [r"feed_filter[^.\n]{0,40}does not exist yet"]),
    ("a runnable orphan sweep",
     ("skribl/sweep.py", r"def main"),
     [r"nothing shipped could (run|invoke) it"]),
    ("selection and move in Flip",
     ("harness/verify_select.py", r"check\("),
     [r"every mistake is currently undo-and-redraw"]),
    # v273. START-HERE's "the next step, and the honest distance" argued at
    # length that the player could not reach its JS byte target without a
    # function-relocation refactor. verify_jsstrip.py had been asserting that it
    # DOES reach it, comfortably, since the serve-time comment strip landed. The
    # document and the suite contradicted each other and only the suite ran.
    ("the player reaching its JS size target",
     ("harness/verify_jsstrip.py", r"REACHES the"),
     [r"STILL DOES NOT REACH",
      r"does not reach [\d,_]{5,}",
      r"\b[\d,]+ B OVER\b",
      r"reaching the [\d,_]{5,} target needs"]),
    # v273. The same section, and FUTURE.md's constraint list, both said a
    # viewer downloads the whole authoring surface. Four editor_*.js files are
    # carved out of the player and this suite asserts each stays carved.
    ("the editor-only files being carved off the player",
     ("harness/verify_player_isolation.py", r"the carves stay carved"),
     [r"every viewer downloads the (entire )?authoring surface",
      r"downloads the entire authoring surface",
      r"serves both the editor and the player[^.]{0,80}\bentire\b"]),
]


def _proof_holds(path, needle):
    f = ROOT / path
    return f.is_file() and re.search(needle, f.read_text(encoding="utf-8")) is not None


def _denials(text, patterns):
    """Where a capability is denied, by PARAGRAPH, not by line.

    The first version of this matched line by line and missed the first thing it
    was pointed at afterwards: FUTURE.md still listed "Selection and transform.
    Lasso, move, scale, rotate ... every mistake is currently undo-and-redraw"
    as ship-worthy, months after all of it shipped, and the gate passed it
    because the phrase wraps between "is" and "currently". Markdown wraps at
    eighty columns, so nearly every multi-word claim straddles a line and a
    line-scoped matcher would have missed most of what this exists to catch.

    Paragraphs are the unit prose is actually written in, so whitespace is
    normalised across the whole paragraph before matching and the reported line
    is where the paragraph starts. The exemption window is the paragraph itself
    plus the six lines above it, which is how a "SUPERSEDED" note above a block
    still covers the block.
    """
    lines = text.splitlines()
    hits = []
    start = None
    for i in range(len(lines) + 1):
        blank = i >= len(lines) or not lines[i].strip()
        if not blank:
            if start is None:
                start = i
            continue
        if start is None:
            continue
        para_lines = lines[start:i]
        para = re.sub(r"\s+", " ", " ".join(para_lines))
        if any(re.search(pat, para, re.I) for pat in patterns):
            window = "\n".join(lines[max(0, start - 6):i])
            if not EXEMPT.search(window):
                hits.append((start + 1, para.strip()[:100]))
        start = None
    return hits


_claim_failures = 0
for _entry in CLAIMS:
    label, (proof_path, proof_needle), patterns = _entry[:3]
    extra = _entry[3] if len(_entry) > 3 else []
    holds = _proof_holds(proof_path, proof_needle)
    check(f"the proof for '{label}' is present ({proof_path})", holds,
          "without it this claim cannot be gated at all")
    if not holds:
        continue
    offenders = []
    for rel in list(CURRENT_DOCS) + list(extra):
        doc = ROOT / rel
        if not doc.is_file():
            continue
        for lineno, text in _denials(doc.read_text(encoding="utf-8"), patterns):
            offenders.append(f"{rel}:{lineno} {text!r}")
    _claim_failures += len(offenders)
    _where = "doc" if not extra else "doc or source file"
    check(f"no current {_where} says '{label}' is unshipped", not offenders,
          " | ".join(offenders[:3]) + (f" (+{len(offenders)-3} more)"
                                       if len(offenders) > 3 else ""))

# The gate has to be able to FAIL, or it is decoration. Feed the matcher the
# exact sentence that shipped in v224 and require a hit; then mark it historical
# the way a real document would and require the hit to disappear.
_probe = "Pad's autosave holds strokes but not media bytes, so drafts are lossy."
check("MUTATION: the matcher catches the sentence that actually shipped",
      len(_denials(_probe, CLAIMS[0][2])) == 1, _probe)
# The regression for the hole above: the same sentence, wrapped the way a
# markdown document wraps it. A line-scoped matcher scores zero here.
_wrapped = ("Pad's autosave holds strokes but not\nmedia bytes, so drafts are "
            "lossy.")
check("MUTATION: ...and catches it WRAPPED across lines, which is how prose is",
      len(_denials(_wrapped, CLAIMS[0][2])) == 1,
      "markdown wraps at 80 columns; a line-scoped matcher misses most claims")
check("MUTATION: a denial split across a blank line is NOT one paragraph",
      not _denials("Pad's autosave holds strokes but not\n\nmedia bytes.",
                   CLAIMS[0][2]),
      "paragraphs are the unit, so unrelated neighbours cannot be glued together")
check("...and an explicitly superseded line is exempt, so history stays sayable",
      not _denials("This is SUPERSEDED:\n" + _probe, CLAIMS[0][2]),
      "a changelog must be able to state what used to be true")
check("...and an unrelated sentence is not a false positive",
      not _denials("Pad's autosave stores strokes and media bytes durably.",
                   CLAIMS[0][2]))


print("\nDOCS — every host seam is in the guide a host is sent to")
# WORKING-AGREEMENTS.md sends an integrator to docs/INTEGRATION.md to mount Skribl in
# another Flask app, and by v281 `player_target` had never appeared in it:
# eight of nine create_blueprint() arguments documented, and the ninth — the
# one that decides whether posting navigates THE HOST'S top-level document
# away — known only to the source. A seam a host cannot find is a seam that
# does not exist for them, and the default being the safe one is exactly what
# stops anybody noticing.
#
# Reflection over the real signature, not a list: a list is the thing that
# went stale. The app-local seams init_skribl() pops from kwargs count too —
# they are arguments a host passes and cannot see any other way.
import ast as _ast
_src = (ROOT / "skribl" / "__init__.py").read_text(encoding="utf-8")
_seams = []
for _n in _ast.walk(_ast.parse(_src)):
    if isinstance(_n, _ast.FunctionDef) and _n.name == "create_blueprint":
        _seams += [a.arg for a in _n.args.args] + [a.arg for a in _n.args.kwonlyargs]
_seams += re.findall(r'kwargs\.pop\("([a-z_]+)"', _src)
_guide = (ROOT / "docs" / "INTEGRATION.md").read_text(encoding="utf-8")
_undocumented = [s for s in _seams if s not in _guide]

check("docs/INTEGRATION.md names every seam a host can pass",
      _seams and not _undocumented,
      ", ".join(_undocumented) + " — read out of create_blueprint()'s "
      "signature, so adding an argument is what fails this"
      if _undocumented else
      f"all {len(_seams)} seams, read from the signature rather than a list")


# THE SEAL HOLDS FOR ITS EXTERNAL LANES, FROM BOTH SIDES (V303-PROC-001; the
# final acquisition review of v303). release_run.hold_for_lanes() sits between
# the last batch and the render and re-reads the attestations until each
# verifies the frozen tree or the hold expires. Driven here with a fake clock
# and a fake sleep so nothing waits: a tree nothing attests must hold and
# recheck, then expire INTO pending -- never into a verified lane; the tree the
# committed attestations actually name must return at once, without sleeping;
# and no hold asked for must not hold. A hold that returned immediately, or
# that reported a lane verified on expiry, is the v303 margin back, or worse.
# ---------------------------------------------------------------------------
# A PARTIAL RUN MUST NOT PUBLISH ITSELF AS THE PROJECT'S RESULT.
#
# run_harness.sh stamps the generated stanzas after EVERY invocation, which is
# what keeps them current after a full battery -- and what put a deliberately
# reddened one-suite calibration run into START-HERE.md twice in one session.
# The existing narrowing guard cannot catch it: that one compares against
# RELEASE.md and engages only when RELEASE.md describes the CURRENT tree, which
# mid-change it does not.
#
# DRIVEN ON THE PREDICATE, with synthetic records, because the alternative is
# running stamp_docs against the real documents to see whether they move.
print("\nDOCS — a run that did not walk the tree does not get to stamp it")
import stamp_docs as _sd                                              # noqa: E402

_disk = _sd.suites_on_disk()
check("the suite count comes from the tree, not from a constant",
      _disk > 50,
      f"{_disk} verify_*.py on disk — a zero here would disable the guard "
      f"entirely, since nothing can cover fewer suites than none")

_whole = {"suites": _disk - 2, "skipped": ["verify_mp4.py", "verify_postgres.py"]}
check("a run that reached every suite, two of them skipping, covers the tree",
      _sd.covers_tree(_whole, _disk),
      f"{_sd.coverage(_whole)} of {_disk} — a SKIP is still the runner having "
      f"walked to that suite, which is the question this asks")

_one = {"suites": 1, "skipped": []}
check("...and a one-suite calibration run does NOT",
      not _sd.covers_tree(_one, _disk),
      f"{_sd.coverage(_one)} of {_disk} — this is the record that reached "
      f"START-HERE.md twice, reading 'RUN NOT GREEN' about a suite reddened "
      f"on purpose")

_batch = {"suites": 6, "skipped": []}
check("...nor does a release_run batch, which is the same shape",
      not _sd.covers_tree(_batch, _disk),
      f"{_sd.coverage(_batch)} of {_disk} — release_run.py rewrites the record "
      f"to cover every batch BEFORE it stamps, so the seal is unaffected")

check("the guard cannot be switched off by an empty tree",
      _sd.covers_tree(_one, 0),
      "with no suites on disk there is nothing to under-cover, and refusing "
      "every stamp forever would be the worse failure")

print("\nDOCS — the seal holds before its final render until every external lane attests")
_lanes = ["verify_mp4.py", "verify_postgres.py"]
_slept, _said, _t = [], [], [0.0]

def _sleep(n):
    _slept.append(n)

def _clock():
    _t[0] += 31.0
    return _t[0]

_pend = _rr.hold_for_lanes("0" * 64, _lanes, 100, sleep=_sleep, clock=_clock, say=_said.append)
check("with no lane attesting the tree, the hold waits and rechecks",
      len(_slept) >= 2 and any(m.startswith("holding") for m in _said),
      f"slept {len(_slept)}x; said {[m[:40] for m in _said]}")
check("...and an expired hold renders the lanes as PENDING, never as verified",
      len(_pend) == 2 and any(m.startswith("HOLD EXPIRED") for m in _said),
      f"pending={_pend}")
_slept.clear(); _said.clear()
_pend0 = _rr.hold_for_lanes("0" * 64, _lanes, 0, sleep=_sleep, clock=_clock, say=_said.append)
check("no hold asked for is no hold: the pending lanes are returned at once",
      len(_pend0) == 2 and not _slept, f"slept {len(_slept)}x, pending={_pend0}")
_named = []
for _f in ("harness/MP4-ATTESTATION.txt", "harness/POSTGRES-ATTESTATION.txt"):
    _m = re.search(r"^tree:\s*([0-9a-f]{64})", (ROOT / _f).read_text(encoding="utf-8"), re.M) \
        if (ROOT / _f).is_file() else None
    _named.append(_m.group(1) if _m else None)
if _named[0] and _named[0] == _named[1]:
    _slept.clear(); _said.clear()
    _done = _rr.hold_for_lanes(_named[0], _lanes, 100, sleep=_sleep, clock=_clock, say=_said.append)
    check("the tree both committed attestations name is not held for at all",
          _done == [] and not _slept, f"pending={_done}, slept {len(_slept)}x")
else:
    _not_applicable.append("the two committed attestations name different trees "
                           "(a seal is in progress), so the no-hold side is not driven")

print("\nDOCS — somebody reads main: a red battery opens an issue, a green one closes it")
# v314. main sat red twice with nobody reading it (DECISIONS v311, v312). The
# `main-watch` job reads the after-merge results (the battery's three and
# Firefox's) and hands them to
# harness/tools/mainwatch.py's decide(), which is driven here, case by case, on
# every pull request -- the job itself only ever runs after a merge, so this is
# the only place its logic is exercised before main needs it.
sys.path.insert(0, str(ROOT / "harness" / "tools"))
import mainwatch as _mw
_S, _U = "abcdef1234567", "https://example/run/1"
_ours = {"number": 7, "title": _mw.MARKER + " at abcdef1"}
_other = {"number": 9, "title": "unrelated bug report"}
_red = {"sqlite": "success", "postgres": "failure", "mp4": "success"}
_green = {"sqlite": "success", "postgres": "success", "mp4": "success"}
_cancel = {"sqlite": "success", "postgres": "cancelled", "mp4": "success"}

_a = _mw.decide(_red, [_other], _S, _U)
check("a red battery with no alarm open OPENS one, naming the failed job and the run",
      [x[0] for x in _a] == ["open"] and "`postgres`" in _a[0][2] and _U in _a[0][2]
      and "`sqlite`" not in _a[0][2], str(_a))
_a = _mw.decide(_red, [_other, _ours], _S, _U)
check("...and with one already open it COMMENTS on that one, rather than opening a second",
      _a == [("comment", 7, _a[0][2])] if _a else False, str(_a))
_a = _mw.decide(_green, [_other, _ours], _S, _U)
check("a fully green battery CLOSES the open alarm, and touches nothing else",
      [(x[0], x[1]) for x in _a] == [("close", 7)], str(_a))
check("...and with no alarm open, green does nothing",
      _mw.decide(_green, [_other], _S, _U) == [], "")
check("a CANCELLED job neither raises nor clears the alarm -- it verified nothing",
      _mw.decide(_cancel, [_ours], _S, _U) == [] and _mw.decide(_cancel, [], _S, _U) == [], "")
check("an empty result set is not green", _mw.decide({}, [_ours], _S, _U) == [], "")

# THE JOB, read as structure rather than grepped as words: its own block in
# the workflow, and the five things that make it an alarm rather than a
# decoration. Each is a way the first draft of a job like this goes quiet.
_wft = (ROOT / ".github" / "workflows" / "harness.yml").read_text(encoding="utf-8")
_mwb = re.search(r"^  main-watch:\n((?:    .*\n|\s*\n)+)", _wft, re.M)
_mwb = _mwb.group(1) if _mwb else ""
check("the main-watch job exists", bool(_mwb), "no `main-watch:` job in harness.yml")
check("...it waits for the four after-merge jobs that gate main (the battery's three and Firefox)",
      re.search(r"^    needs:\s*\[\s*sqlite\s*,\s*postgres\s*,\s*mp4\s*,\s*firefox\s*\]\s*$", _mwb, re.M) is not None,
      "a job that does not need a lane cannot see it fail")
# WebKit runs after every merge and shows its own result, but opens no red-main
# issue: a slow Ubuntu mirror timed its install out twice after v328 (the
# owner's yes, after the v329 seal). A webkit in needs: would put that back.
check("...and not for WebKit, whose slow installs are not main's red",
      not re.search(r"^    needs:.*\bwebkit\b", _mwb, re.M) and "needs.webkit" not in _mwb,
      "main-watch needs webkit again")
_if = re.search(r"^    if:\s*(.+)$", _mwb, re.M)
_if = _if.group(1) if _if else ""
check("...it runs when they FAIL (always()) and only on a push to main",
      "always()" in _if and "github.event_name == 'push'" in _if
      and "github.ref == 'refs/heads/main'" in _if,
      f"if: {_if!r} -- without always() GitHub skips it on a failed need, which "
      f"is the only case it exists for")
check("...its token can write issues and nothing broader",
      re.search(r"^    permissions:\n      contents: read\n      issues: write\n", _mwb, re.M) is not None,
      "permissions block missing or wider than contents:read + issues:write")
check("...and it hands decide() every lane's result",
      all(f'"{j}": "${{{{ needs.{j}.result }}}}"' in _mwb for j in ("sqlite", "postgres", "mp4", "firefox"))
      and "harness/tools/mainwatch.py" in _mwb, "JOB_RESULTS must name all four needs")

# MAIN'S CI SHARDS RUN EVERY SUITE, ONCE, AND TWICE WHERE A SECOND RUN CAN
# TELL SOMETHING. Each battery job is a matrix of shards, and each shard runs
# the names harness/shard.py prints for its lane and "I/N". A picker that
# dropped a suite would stop CI testing it with every row green; a matrix that
# grew without the N in its run line would hand a shard nothing, and
# run_harness.sh given nothing runs everything, into the shard's timeout.
# SINCE DEC 23 THE TWO LANES DIFFER: sqlite runs every suite; postgresql runs
# every suite but those that are the same run on both databases
# (shard.SAME_ON_BOTH: nothing put to the shared server's database, measured
# by run_harness.sh's own count, and no database named for itself), and the
# sqlite lane asks every run whether a listed suite still puts nothing there.
# Read as the workflow's structure and the picker's own output, not as words.
print("\nDOCS — every session on this repository starts at max effort")
# THE OWNER HAD TO ASK EVERY TIME (Dec 20: "I want max effort to stay on! Always."; Dec 26: "You never start in max
# effort mode"). The project's own settings hold it, in the one way of theirs that works: the VARIABLE. The settings
# key `effortLevel` takes no "max": it is ignored, nothing is said, and the session starts at the model's own default,
# medium (each tried Dec 26 against Claude Code itself: DECISIONS.md, "Max effort, always"). A release archive carries
# no .claude, so this is asked of a checkout.
if (ROOT / ".git").exists():
    import json as _ej
    _ef = ROOT / ".claude" / "settings.json"
    try:
        _es = _ej.loads(_ef.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        _es = {"unreadable": str(exc)[:120]}
    _env = _es.get("env") if isinstance(_es.get("env"), dict) else {}
    check("the project's settings start every session at max effort, by the variable and not by the key that ignores it",
          _env.get("CLAUDE_CODE_EFFORT_LEVEL") == "max", f".claude/settings.json: {_ej.dumps(_es)[:200]}")
else:
    _not_applicable.append("an unpacked archive carries no .claude, so the sessions' effort is not asked")

print("\nCI SHARDS — sqlite runs every suite once; postgresql every suite that can tell a database")
sys.path.insert(0, str(ROOT / "harness"))
import shard as _shard
_sizes = {}
for _job, _lane, _ask in (("sqlite", "sqlite", r"shard\.py \$\{\{ matrix\.shard \}\}/(\d+)"),
                          ("postgres", "postgresql", r"shard\.py postgresql \$\{\{ matrix\.shard \}\}/(\d+)")):
    _jb = re.search(r"^  %s:\n((?:    .*\n|\s*\n)+)" % _job, _wft, re.M)
    _jb = _jb.group(1) if _jb else ""
    _mx = re.search(r"^        shard:\s*\[([\d,\s]+)\]\s*$", _jb, re.M)
    _ids = [int(x) for x in _mx.group(1).split(",") if x.strip()] if _mx else []
    _runs = re.findall(_ask, _jb)
    check(f"the {_job} job is a matrix of shards 1..N",
          bool(_ids) and _ids == list(range(1, len(_ids) + 1)), f"shard: {_ids}")
    check(f"...and its run line asks shard.py for its own lane's I/N with N the matrix's size",
          bool(_ids) and _runs == [str(len(_ids))], f"a matrix of {len(_ids)}; run lines say {_runs}")
    _names = re.findall(r"^    name: harness \(%s \$\{\{ matrix\.shard \}\}/(\d+)\)$" % _lane, _jb, re.M)
    check(f"...and its name says the same N", bool(_ids) and _names == [str(len(_ids))], f"named {_names}")
    _sizes[_lane] = len(_ids)
_n, _m = _sizes.get("sqlite", 0), _sizes.get("postgresql", 0)
_disk = sorted(p.name for p in (ROOT / "harness").glob("verify_*.py"))
_parts = _shard.shards(_n) if _n else []
_got = [s for p in _parts for s in p]
check(f"sqlite's {_n} shards cover every suite on disk exactly once",
      bool(_parts) and sorted(_got) == _disk and len(_got) == len(set(_got)),
      f"{len(_got)} names ({len(set(_got))} distinct) for {len(_disk)} suites")
_pparts = _shard.shards(_m, "postgresql") if _m else []
_pgot = [s for p in _pparts for s in p]
_pwant = [s for s in _disk if s not in _shard.SAME_ON_BOTH]
check(f"postgresql's {_m} shards cover every suite that can tell a database exactly once, and no other",
      bool(_pparts) and sorted(_pgot) == _pwant and len(_pgot) == len(set(_pgot)),
      f"{len(_pgot)} names for {len(_pwant)} suites ({len(_shard.SAME_ON_BOTH)} are the same on both)")
check("...no shard of either is empty", bool(_parts) and all(_parts) and bool(_pparts) and all(_pparts),
      "an empty shard runs every suite, into its timeout")
check("...a suite listed as the same on both is on disk and names no database for itself (one of its own through"
      " owndb, PostgreSQL by name, DATABASE_URL read from the environment)",
      all(s in _disk and not _shard.names_a_database(_shard.suite_source(s)) for s in _shard.SAME_ON_BOTH),
      str(sorted(s for s in _shard.SAME_ON_BOTH
                 if s not in _disk or _shard.names_a_database(_shard.suite_source(s)))[:6]))
check("...and a suite that runs another suite's file is what that file is: the posts' second half asks for a"
      " database of its own as the first does, and is not listed",
      _shard.names_a_database(_shard.suite_source("verify_socialposts2.py"))
      and "verify_socialposts2.py" not in _shard.SAME_ON_BOTH
      and not _shard.names_a_database((ROOT / "harness" / "verify_socialposts2.py").read_text()),
      "read alone it names nothing: the list would have taken 153 rows of the site's posts off PostgreSQL")
check("...and the sqlite lane asks each run whether a listed suite still puts nothing to the database"
      " (shard.py --same-check, on the table run_harness.sh leaves)",
      re.search(r"python3 harness/shard\.py --same-check ", re.search(r"^  sqlite:\n((?:    .*\n|\s*\n)+)", _wft, re.M).group(1)) is not None
      and "skribl-suite-table.txt" in (ROOT / "harness" / "run_harness.sh").read_text(),
      "without it the list goes stale with every row green")
_bad_same = _shard.same_check_rows(["verify_x.py 10.0 0", "verify_listed.py 12.5 3", "verify_other.py 1.0 9"], {"verify_listed.py", "verify_x.py"}) \
    if hasattr(_shard, "same_check_rows") else None
check("...which names a listed suite that put something there, and no other (driven with a table of its own)",
      _bad_same == [("verify_listed.py", 3)], str(_bad_same))
check("...verify_postgres.py is in each lane's shard 1, where the postgres job's attestation steps run",
      bool(_parts) and "verify_postgres.py" in _parts[0] and bool(_pparts) and "verify_postgres.py" in _pparts[0]
      and len(re.findall(r"if: (?:always\(\) && )?matrix\.shard == 1$", _wft, re.M)) >= 5,
      "the attestation reads shard 1's run record")
check("...and every measured weight still names a suite",
      not set(_shard.MEASURED) - set(_disk), str(sorted(set(_shard.MEASURED) - set(_disk))))

bad = [r for r in results if not r[0]]
# The leading "N/M passed" token is a contract run_harness.sh parses with a
# LEADING-anchored regex, so trailing text is safe — that is how the FAILURES
# tail already works. Anything added here goes after it, never before.
print(f"\n{'='*62}\n{len(results)-len(bad)}/{len(results)} passed" +
      (f"  ({len(_not_applicable)} not applicable: "
       + "; ".join(_not_applicable) + ")" if _not_applicable else "") +
      ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
# This suite printed its failures and then exited 0, so run_harness.sh — which
# takes ok/FAIL from the exit code — reported it as "ok — 32/33 passed" and the
# aggregate counted the run as PASS with a failed assertion in it. A suite that
# fails must SAY so in the only channel the runner reads.
import sys
sys.exit(1 if bad else 0)
