#!/usr/bin/env python3
"""A new check shown red: each part broken on its own server.

WORKING-AGREEMENTS.md: "Run every new check against one case you know is BAD
and one you know is GOOD", and the owner's way of doing it, each part broken
on its own server. This is that, scripted (Dec 21, from X3's calibration:
nineteen breaks of verify_waterahead, three at a time).

    python3 harness/tools/breaks.py BREAKS.json [name,name,...]

BREAKS.json names the suite, the variable that runs part of it, and the breaks:

    {"suite": "verify_waterahead.py", "only_var": "WATERAHEAD_ONLY",
     "breaks": [
       {"name": "control", "parts": "flip"},
       {"name": "stop-keeps-thread", "file": "skribl/static/lib/watercolor.js",
        "old": "stop: function () { h.on = false; quit(); }",
        "new": "stop: function () { h.on = false; }", "parts": "flip"}]}

Each break (or only those named) gets a worktree of HEAD, its one change
(refused unless `old` is there exactly once), this tree's copy of the suite
(so a suite still being written can be calibrated), and a server of its own
from that copy (harness/bootstrap.sh, a fresh database, port PORT0 + its
place in the list). The suite runs in the copy, so a suite that boots its own
server boots the broken code too, with SKRIBL_BASE at the copy's server and
`only_var` set to the break's `parts` (empty: the whole suite). Then the
server stops and the worktree goes. A break with no `file` is the unbroken
tree: run one beside the breaks, under the same load.

THE CODE UNDER TEST IS HEAD: commit it first. Only the suite is taken from
the working tree. Prints, for each break, the suite's summary line and the
rows that went red; each suite's log is kept in LOGS (default: a folder
`breaks-logs` beside BREAKS.json). JOBS (default 3) at once; VENV (default
/tmp/skribl-venv); PORT0 (default 5201).
"""
import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    spec_path = Path(sys.argv[1]).resolve()
    spec = json.loads(spec_path.read_text())
    pick = set(sys.argv[2].split(",")) if len(sys.argv) > 2 and sys.argv[2] else None
    breaks = [b for b in spec["breaks"] if not pick or b["name"] in pick]
    venv = os.environ.get("VENV", "/tmp/skribl-venv")
    port0 = int(os.environ.get("PORT0", "5201"))
    logs = Path(os.environ.get("LOGS", spec_path.parent / "breaks-logs")).resolve()
    logs.mkdir(parents=True, exist_ok=True)
    wts = logs / "worktrees"
    wts.mkdir(exist_ok=True)
    suite = spec["suite"]
    sem = threading.Semaphore(int(os.environ.get("JOBS", "3")))
    out = {}

    def run(k, br):
        name, port, wt = br["name"], port0 + k, wts / br["name"]
        with sem:
            t0 = time.time()
            subprocess.run(["git", "worktree", "remove", "--force", str(wt)], cwd=ROOT, capture_output=True)
            subprocess.run(["git", "worktree", "add", "--detach", str(wt), "HEAD"], cwd=ROOT, check=True, capture_output=True)
            try:
                if br.get("file"):
                    p = wt / br["file"]
                    s = p.read_text()
                    n = s.count(br["old"])
                    if n != 1:
                        out[name] = f"THE BREAK DID NOT APPLY ({n} matches of its old text)"
                        return
                    p.write_text(s.replace(br["old"], br["new"]))
                (wt / "harness" / suite).write_text((ROOT / "harness" / suite).read_text())
                boot = subprocess.run(["bash", str(wt / "harness/bootstrap.sh"), venv, str(port)], capture_output=True, text=True)
                if boot.returncode:
                    out[name] = "ITS SERVER DID NOT START: " + (boot.stdout + boot.stderr)[-300:]
                    return
                env = dict(os.environ, SKRIBL_BASE=f"http://127.0.0.1:{port}", PATH=f"{venv}/bin:" + os.environ.get("PATH", ""))
                if br.get("parts"):
                    env[spec["only_var"]] = br["parts"]
                r = subprocess.run(["python3", str(wt / "harness" / suite)], cwd=wt / "harness", env=env,
                                   capture_output=True, text=True, timeout=int(br.get("timeout", 1200)))
                (logs / f"{name}.log").write_text(r.stdout + r.stderr)
                reds = [ln.strip()[7:110] for ln in r.stdout.splitlines() if ln.strip().startswith("[FAIL]")]
                summ = next((ln for ln in r.stdout.splitlines() if re.match(r"\d+/\d+ passed", ln)),
                            "no summary: " + (r.stderr or "")[-300:])
                out[name] = f"{summ.split('  FAILURES')[0]} in {round(time.time() - t0)} s; red: " + (" | ".join(reds) if reds else "none")
            finally:
                subprocess.run(["fuser", "-k", f"{port}/tcp"], capture_output=True)
                subprocess.run(["git", "worktree", "remove", "--force", str(wt)], cwd=ROOT, capture_output=True)

    threads = [threading.Thread(target=run, args=(k, br)) for k, br in enumerate(breaks)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    width = max((len(b["name"]) for b in breaks), default=0) + 2
    for br in breaks:
        print(f"{br['name']:<{width}}{out.get(br['name'], 'NOT RUN')}")


if __name__ == "__main__":
    main()
