#!/usr/bin/env python3
"""WHAT THE STUDIO WAS PROMISED WITH NO SIGNAL REACHES IT, whatever the canvas
holds by then (section 27 of verify_studio.py), and 9 (no page errors) after it.

Done with no signal says "Kept on this device. Your Studio gets it when you're
back online." New in between, or a file opened, and the drawing it was said of
was nowhere (Dec 26). lib/tostudio.js keeps it whole and sends it. That file
runs the rest; this runs it again with STUDIO_HALF=3 (its TWO HALVES).
STUDIO_ED=Pad or Flip, and STUDIO_ROW=<words>[|<words>], run one editor or the
stories those words name.
"""
import os
import runpy
from pathlib import Path

os.environ["STUDIO_HALF"] = "3"
runpy.run_path(str(Path(__file__).with_name("verify_studio.py")), run_name="__main__")
