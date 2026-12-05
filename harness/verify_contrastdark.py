#!/usr/bin/env python3
"""Every word on every sheet, in dark, read against what is painted behind it.

verify_contrast.py's dark half. That file reads the light theme; this runs it
again with CONTRAST_SCHEME=dark, so the two take a shard's time in two halves
(Dec 5: whole, it ran past its 1,800 s on CI's postgresql shard, main after
#1216). What it reads, and why, is verify_contrast.py's docstring; its TWO
HALVES says why nothing it compares is split apart. CONTRAST_ONLY works here
as it does there.
"""
import os
import runpy
from pathlib import Path

os.environ["CONTRAST_SCHEME"] = "dark"
runpy.run_path(str(Path(__file__).with_name("verify_contrast.py")), run_name="__main__")
