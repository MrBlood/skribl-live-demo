#!/usr/bin/env python3
"""A run on GitHub, read: how many of its jobs are green, and for each red one the suites that failed and their rows.

    python3 harness/tools/ghrun.py RUN [--wait]
    python3 harness/tools/ghrun.py BRANCH          the newest run asked for on that branch, or main's own

A job's log carries a staged failure (verify_runreport prints one of its own: WORKING-AGREEMENTS.md), so the reds are read off
the `verify_x.py: FAIL` lines alone. --wait looks again once a minute until the run is over. It reads, with `gh api`; it asks for
nothing and stops nothing. A run of main's that says cancelled was waiting behind another when the next merge took its place: the
newer run holds both."""
import json
import re
import subprocess
import sys
import time

REPO = "repos/MrBlood/skribl-live-demo"


def api(path):
    out = subprocess.run(["gh", "api", f"{REPO}/{path}"], capture_output=True, text=True)
    return out.stdout if not out.returncode else ""


def jobs(run):
    return json.loads(api(f"actions/runs/{run}/jobs?per_page=100") or '{"jobs": []}')["jobs"]


def main():
    words = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not words:
        sys.exit(__doc__)
    run = words[0]
    if not run.isdigit():
        runs = json.loads(api(f"actions/runs?branch={run}&per_page=10") or '{"workflow_runs": []}')["workflow_runs"]
        runs = [r for r in runs if r["name"] == "harness" and r["event"] != "pull_request"]
        if not runs:
            sys.exit(f"no run of the battery on {run}")
        run = str(runs[0]["id"])
    while True:
        r, all_ = json.loads(api(f"actions/runs/{run}") or "{}"), jobs(run)
        if "--wait" not in sys.argv or r.get("status") == "completed":
            break
        time.sleep(60)
    count = {}
    for j in all_:
        k = j["conclusion"] or j["status"]
        count[k] = count.get(k, 0) + 1
    print(f"run {run} on {r.get('head_branch')} {str(r.get('head_sha'))[:8]}: {r.get('status')} {r.get('conclusion') or ''};", ", ".join(f"{k} {n}" for k, n in sorted(count.items())))
    for j in all_:
        if j["conclusion"] in ("failure", "timed_out"):
            log, stamp = api(f"actions/jobs/{j['id']}/logs"), r"(?m)^\S+Z\s+"
            print(f"\n{j['name']} ({j['id']})")
            for line in dict.fromkeys(re.findall(stamp + r"(verify_\w+\.py: FAIL.*|verify_\w+\.py \| \[FAIL\].*)$", log)):
                print("  ", line[:420])


if __name__ == "__main__":
    main()
