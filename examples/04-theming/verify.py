"""
Smoke test for 04-theming. See SUITE.md "04 -- theming" for the required
markers this checks.
"""

import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..")))
import bootstrap  # noqa: E402

dist = bootstrap.inky_example("04-theming")
northwind_path = os.path.join(dist, "promo-northwind.html")
midnight_path = os.path.join(dist, "promo-midnight.html")

if not os.path.isfile(northwind_path) or not os.path.isfile(midnight_path):
    print("04-theming: missing promo-northwind.html and/or promo-midnight.html -- run examples/04-theming/run.py first", file=sys.stderr)
    sys.exit(1)

with open(northwind_path, encoding="utf-8") as f:
    northwind = f.read()
with open(midnight_path, encoding="utf-8") as f:
    midnight = f.read()

failures = 0

if "#6f4e37" not in northwind:
    print("04-theming: expected the northwind theme color #6f4e37 in promo-northwind.html", file=sys.stderr)
    failures += 1

if "#4a6cf7" not in midnight:
    print("04-theming: expected the midnight theme color #4a6cf7 in promo-midnight.html", file=sys.stderr)
    failures += 1

if northwind == midnight:
    print("04-theming: promo-northwind.html and promo-midnight.html are byte-identical -- the theme swap did not take effect", file=sys.stderr)
    failures += 1

if failures > 0:
    sys.exit(1)

print("04-theming: ok")
