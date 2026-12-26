#!/usr/bin/env python3
"""The Studio, the second half: THE PIECES THAT KEEP THEMSELVES (sections 23 to
26 of verify_studio.py), and 9 (no page errors) after them.

That file runs the rest; this runs it again with STUDIO_HALF=2 (its TWO
HALVES). What each section reads, and why, is its docstring. STUDIO_PART and
STUDIO_ED work here as they do there.
"""
import os
import runpy
from pathlib import Path

os.environ["STUDIO_HALF"] = "2"
runpy.run_path(str(Path(__file__).with_name("verify_studio.py")), run_name="__main__")
