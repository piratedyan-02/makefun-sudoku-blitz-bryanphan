#!/usr/bin/env python3
"""Check main.py against the public sample from the bounty description.

Usage: python3 check_sample.py
"""
import subprocess
import sys

EXPECTED = [
    "534678912672195348198342567859761423426853791713924856961537284287419635345286179",
    "519748632783652419426139875357986241264317598198524367975863124832491756641275983",
]

proc = subprocess.run(
    [sys.executable, "main.py"], stdin=open("sample.txt"),
    capture_output=True, text=True)
if proc.returncode != 0:
    print("FAIL: main.py exited", proc.returncode)
    print(proc.stderr)
    sys.exit(1)
got = proc.stdout.splitlines()
if got == EXPECTED:
    print("PASS: sample output matches expected (%d lines)" % len(got))
else:
    print("FAIL: output mismatch")
    for i, (g, e) in enumerate(zip(got, EXPECTED)):
        print("line %d: got      %s" % (i, g))
        print("line %d: expected %s" % (i, e))
    sys.exit(1)
