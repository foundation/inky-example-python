"""
Smoke test for 08-outlook-hybrid. See SUITE.md "08 -- outlook-hybrid" for
the required markers this checks.
"""

import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..")))
import bootstrap  # noqa: E402

dist = bootstrap.inky_example("08-outlook-hybrid")
path = os.path.join(dist, "launch.html")

if not os.path.isfile(path):
    print(f"08-outlook-hybrid: missing {path} -- run examples/08-outlook-hybrid/run.py first", file=sys.stderr)
    sys.exit(1)

with open(path, encoding="utf-8") as f:
    html = f.read()

failures = 0

if "<!--[if mso]>" not in html:
    print("08-outlook-hybrid: expected '<!--[if mso]>' in output", file=sys.stderr)
    failures += 1

if "v:roundrect" not in html:
    print("08-outlook-hybrid: expected 'v:roundrect' (bulletproof button VML) in output", file=sys.stderr)
    failures += 1

# Every MSO conditional open ("[if mso]" or "[if !mso]") must have a
# matching "[endif]" close.
opens = html.count("[if mso]") + html.count("[if !mso]")
closes = html.count("[endif]")
if opens == 0:
    print("08-outlook-hybrid: found no MSO conditional opens at all", file=sys.stderr)
    failures += 1
elif opens != closes:
    print(f"08-outlook-hybrid: unbalanced MSO conditionals -- {opens} opens vs {closes} closes", file=sys.stderr)
    failures += 1

if failures > 0:
    sys.exit(1)

print("08-outlook-hybrid: ok")
