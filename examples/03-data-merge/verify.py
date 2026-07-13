"""
Smoke test for 03-data-merge. See SUITE.md "03 -- data-merge" for the
required markers this checks.
"""

import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..")))
import bootstrap  # noqa: E402

dist = bootstrap.inky_example("03-data-merge")
path = os.path.join(dist, "order.html")

if not os.path.isfile(path):
    print(f"03-data-merge: missing {path} -- run examples/03-data-merge/run.py first", file=sys.stderr)
    sys.exit(1)

with open(path, encoding="utf-8") as f:
    html = f.read()

failures = 0

if "NW-10482" not in html:
    print("03-data-merge: expected the order number NW-10482 (customer/order variables did not merge)", file=sys.stderr)
    failures += 1

row_count = html.count('<tr class="line-item"')
if row_count != 3:
    print(f"03-data-merge: expected exactly 3 line-item rows, found {row_count}", file=sys.stderr)
    failures += 1

if "{%" in html:
    print("03-data-merge: found un-merged '{%' template syntax in output", file=sys.stderr)
    failures += 1

if failures > 0:
    sys.exit(1)

print("03-data-merge: ok")
