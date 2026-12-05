#!/usr/bin/env python3
"""Posts on the Skribl site, the second half: the sections of
verify_socialposts.py that its FIRST_HALF does not name, and 8 (no page
errors) with them.

That file runs the first half; this runs it again with SOCIALPOSTS_HALF=2,
so the two take a shard's time in two halves (Dec 5: whole, it ran past its
900 s on CI's postgresql shard, main after #1220, every row it had read
green, and its limit had been raised once already). What it reads, and why,
is verify_socialposts.py's docstring; its TWO HALVES says how a section
finds its half. SOCIALPOSTS_PART works here as it does there.
"""
import os
import runpy
from pathlib import Path

os.environ["SOCIALPOSTS_HALF"] = "2"
runpy.run_path(str(Path(__file__).with_name("verify_socialposts.py")), run_name="__main__")
