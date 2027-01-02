"""Breaks, one at a time, in the folder of copies; and what the change's own suites say of each. breaks.py <name,...|all>"""
import os, re, subprocess, sys, time
ROOT = "/tmp/claude-0/s/828744287579/scratchpad/cold2/"; B, M = ROOT + "change/", ROOT + "mine/mut/"
R, S, J, T, RO = "skribl/room.py", "skribl/storage.py", "social/static/running.js", "social/running.py", "skribl/routes.py"
BR = {
 "none": [],
 "the text made another (jsonb on its way)": [(R, "CAST(CAST(payload_json AS text) AS json)", "CAST(CAST(payload_json AS jsonb) AS json)")],
 "it waits for a row somebody has": [(R, "FOR NO KEY UPDATE SKIP LOCKED", "FOR NO KEY UPDATE")],
 "not committed after each": [(R, "        s.execute(_AGAIN, {\"i\": i})\n        if commit is not None:\n            commit()\n", "        s.execute(_AGAIN, {\"i\": i})\n")],
 "no INDEX_CLEANUP": [(R, "VACUUM (INDEX_CLEANUP ON) skribl_posts", "VACUUM skribl_posts")],
 "the sweep does nothing": [(R, "                conn.execute(sa.text(\"VACUUM (INDEX_CLEANUP ON) skribl_posts\"))", "                pass")],
 "no sweep as it goes": [(R, "if since and since + (size or 0) > min(16_000_000, max(1_000_000, empty // 8)):", "if False:")],
 "the oldest first": [(R, "order_by(SkriblPost.id.desc())", "order_by(SkriblPost.id)"), (R, "some.where(SkriblPost.id < before)", "some.where(SkriblPost.id > before)")],
 "never enough": [(R, "if empty * 12 < held:", "if False:")],
 "enough at once": [(R, "if empty * 12 < held:", "if True:")],
 "the connection left impatient": [(R, "                conn.execute(sa.text(\"RESET lock_timeout\"))", "                pass")],
 "no first sweep": [(R, "        commit()\n        _sweep()\n    empty, held", "        commit()\n    empty, held")],
 "no last sweep": [(R, "    if commit is not None:\n        commit()\n        _sweep()\n    left", "    if commit is not None:\n        commit()\n    left")],
 "what it says is left is wrong by one": [(R, "len(rows) - written", "max(0, len(rows) - written - 1)")],
 "the page list itself written into": [(S, "payload[\"frames\"] = list(payload[\"frames\"])", "pass")],
 "the page itself written into": [(S, "payload[\"frames\"][page] = dict(payload[\"frames\"][page])", "pass")],
 "the slot itself written into": [(S, "            container[slot] = dict(container[slot])\n", "")],
 "learned with no savepoint": [(S, "    try:\n        with _waiting_for_nobody(s):\n            return bool(s.execute(_sa.update(SkriblPost)", "    try:\n        if True:\n            return bool(s.execute(_sa.update(SkriblPost)")],
 "learned waits": [(S, "set_config('lock_timeout', '50ms', true)", "set_config('lock_timeout', '20s', true)")],
 "the patience not put back": [(S, "        if patient is not None and s.is_active:\n", "        if False:\n")],
 "on a photo not put right": [(RO, "            late[\"on_photo\"] = False", "            pass")],
 "backfill takes no row": [(S, "one.populate_existing().with_for_update(key_share=True)", "one")],
 "still is never": [(J, "return !!still;", "return false;")],
 "spare offered for a little": [(T, "max(SPARE, of.get(\"drawings\", 0) // 4)", "SPARE")],
 "tidy does not ask whether there is any": [(T, "if before is None and not spare(room_taken()):", "if False:")],
 "signed out is not said": [(J, "if (r.status > 400 && r.status < 429)", "if (false)")],
}
def put(name):
    for f in {R, S, J, T, RO}: open(M + f, "w").write(open(B + f).read())
    for f, x, y in BR[name]:
        t = open(M + f).read(); assert t.count(x) == 1, (name, t.count(x), x); open(M + f, "w").write(t.replace(x, y))
if __name__ == "__main__":
    names = list(BR) if sys.argv[1] == "all" else sys.argv[1].split("|"); suites = os.environ.get("SUITES", "verify_songsonce.py:SONGSONCE_ONLY=14,15").split(";")
    for n in BR: put(n)      # (each is there to be made)
    for n in names:
        put(n); out = []
        for s in suites:
            f, _, e = s.partition(":"); env = dict(os.environ, DATABASE_URL="postgresql://postgres@127.0.0.1:5433/postgres", PYTHONDONTWRITEBYTECODE="1", PATH="/tmp/skribl-venv/bin:" + os.environ["PATH"]); k, _, v = e.partition("="); k and env.update({k: v}); t = time.time()
            try: r = subprocess.run(["/tmp/skribl-venv/bin/python3", "harness/" + f], cwd=M, env=env, capture_output=True, text=True, timeout=420); o = r.stdout + r.stderr; rc = r.returncode
            except subprocess.TimeoutExpired as ex: o = (ex.stdout or b"").decode() if isinstance(ex.stdout, bytes) else (ex.stdout or ""); rc = "NEVER ENDED"
            bad = re.findall(r"^.*(?:FAIL|✗|not ok|Traceback).*$", o, re.M); out.append(f"{f} {e} exit {rc} in {time.time() - t:.0f} s: " + (" | ".join(x.strip()[:170] for x in bad[:4]) if bad else o.strip().splitlines()[-1][:120] if o.strip() else "nothing said"))
        print(f"## {n}\n   " + "\n   ".join(out), flush=True)
    put("none")
