#!/usr/bin/env python3
"""Draw back, the second file: the section of verify_socialdrawback.py that
its LATER names (27, a post's own page on a phone: a tall drawing stands
whole above the foot, and where friends have drawn back Home's own line rests
on the foot while the draw-backs are out of sight), and 10 (no page errors)
with it.

That file runs every other section; this runs it again with
SOCIALDRAWBACK_HALF=2, so the two take a shard's time in two (Dec 24: the
first file stood at 530 s of the 900 CI gives it, and its budget's own note
says its next section belongs in a suite of its own). What it reads, and why,
is verify_socialdrawback.py's docstring; its TWO FILES says how a section
finds its file. SOCIALDRAWBACK_PART works here as it does there.
"""
import os
import runpy
from pathlib import Path

os.environ["SOCIALDRAWBACK_HALF"] = "2"
runpy.run_path(str(Path(__file__).with_name("verify_socialdrawback.py")), run_name="__main__")
