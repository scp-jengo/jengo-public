"""Old name from task 4806, kept so the documented command still works.

The inventory is now research/repo-inventory.py (task 4979: --root, --json, nested clones, dirty/unpushed state).
This wrapper runs it with the original dev-server roots and depth 1, which reproduces the 4806 baseline.
Usage: python repo-inventory-4806.py [--list]
"""
import os
import subprocess
import sys

here = os.path.dirname(os.path.abspath(__file__))
roots = [r"C:\projects", r"<jengo-root>", r"C:\buildagents", r"C:\buildagents\worktrees"]
args = [sys.executable, os.path.join(here, "repo-inventory.py"), "--depth", "1", "--machine", "dev-server"]
for r in roots:
    args += ["--root", r]
sys.exit(subprocess.call(args + sys.argv[1:]))
