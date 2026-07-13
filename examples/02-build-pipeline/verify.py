"""
Smoke test for 02-build-pipeline. See SUITE.md "02 -- build-pipeline" for
the required markers this checks.
"""

import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..")))
import bootstrap  # noqa: E402

dist = bootstrap.inky_example("02-build-pipeline")
path = os.path.join(dist, "email.html")

if not os.path.isfile(path):
    print(f"02-build-pipeline: missing {path} -- run examples/02-build-pipeline/run.py first", file=sys.stderr)
    sys.exit(1)

with open(path, encoding="utf-8") as f:
    html = f.read()

failures = 0

if "<html" not in html:
    print("02-build-pipeline: expected <html -- the shared layout was not applied", file=sys.stderr)
    failures += 1

if "Northwind Coffee" not in html:
    print('02-build-pipeline: expected the shared header include\'s wordmark text ("Northwind Coffee")', file=sys.stderr)
    failures += 1

if "#6f4e37" not in html:
    print("02-build-pipeline: expected the compiled northwind theme color #6f4e37 (linked SCSS was not compiled in)", file=sys.stderr)
    failures += 1

if failures > 0:
    sys.exit(1)

print("02-build-pipeline: ok")
