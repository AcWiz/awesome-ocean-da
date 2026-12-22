#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Run every deterministic repository generator in the required order."""

from pathlib import Path
import subprocess
import sys


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
GENERATORS = (
    "scripts/site_generation/update_index.py",
    "scripts/site_generation/regenerate_main_readme.py",
    "scripts/site_generation/generate_year_pages.py",
    "scripts/site_generation/generate_hierarchy_pages.py",
    "scripts/site_generation/generate_tag_pages_from_json.py",
)


def main() -> int:
    for script in GENERATORS:
        print(f"\n==> {script}", flush=True)
        completed = subprocess.run(
            [sys.executable, script],
            cwd=PROJECT_ROOT,
            check=False,
        )
        if completed.returncode:
            return completed.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
