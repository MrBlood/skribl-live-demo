#!/usr/bin/env python3
"""Kept while it is made, the fourth part: ONE DRAWING OPEN IN TWO TABS OF ONE
DOOR, ON FLIP (section 15 of verify_keepdrawing.py), and 11 (no page errors)
after it. The Pad's is verify_keepdrawing3.py, in a file of its own: the two together take over the
ten minutes CI gives a suite.

That file, run again with KEEPDRAWING_HALF=3; what it reads, and why, is its
docstring. KEEP_PART works here as it does there; KEEP_ED=both runs both
editors, and KEEP_STORY=<words> the stories with those words (calibration).
"""
import os
import runpy
from pathlib import Path

os.environ["KEEPDRAWING_HALF"] = "3"
os.environ.setdefault("KEEP_ED", "flip")
runpy.run_path(str(Path(__file__).with_name("verify_keepdrawing.py")), run_name="__main__")
