#!/usr/bin/env python3
"""WHAT THE STUDIO WAS PROMISED WITH NO SIGNAL REACHES IT, Flip's stories: the
other half of verify_tostudio.py, whose docstring says what they are.
"""
import os
import runpy
from pathlib import Path

os.environ["STUDIO_HALF"] = "3"
os.environ.setdefault("STUDIO_ED", "Flip")
runpy.run_path(str(Path(__file__).with_name("verify_studio.py")), run_name="__main__")
