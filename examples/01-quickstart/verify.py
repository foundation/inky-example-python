"""
Smoke test for 01-quickstart. See SUITE.md "01 -- quickstart" for the
required markers this checks.
"""

import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..")))
import bootstrap  # noqa: E402

dist = bootstrap.inky_example("01-quickstart")
path = os.path.join(dist, "output.html")

if not os.path.isfile(path):
    print(f"01-quickstart: missing {path} -- run examples/01-quickstart/run.py first", file=sys.stderr)
    sys.exit(1)

with open(path, encoding="utf-8") as f:
    html = f.read()

failures = 0

if 'class="button"' not in html:
    print('01-quickstart: expected class="button" in output (transform did not run the button component)', file=sys.stderr)
    failures += 1

if "<button" in html:
    print("01-quickstart: found a bare <button> tag -- transform should have replaced it with table markup", file=sys.stderr)
    failures += 1

if failures > 0:
    sys.exit(1)

print("01-quickstart: ok")
