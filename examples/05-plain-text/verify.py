"""
Smoke test for 05-plain-text. See SUITE.md "05 -- plain-text" for the
required markers this checks.
"""

import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..")))
import bootstrap  # noqa: E402

dist = bootstrap.inky_example("05-plain-text")
html_path = os.path.join(dist, "digest.html")
txt_path = os.path.join(dist, "digest.txt")

if not os.path.isfile(html_path) or not os.path.isfile(txt_path):
    print("05-plain-text: missing digest.html and/or digest.txt -- run examples/05-plain-text/run.py first", file=sys.stderr)
    sys.exit(1)

with open(html_path, encoding="utf-8") as f:
    html = f.read()
with open(txt_path, encoding="utf-8") as f:
    text = f.read()

failures = 0

# The plain-text renderer uppercases headings, so compare case-insensitively.
headline = "This week at Northwind Coffee"
if headline not in html:
    print(f'05-plain-text: expected the digest headline "{headline}" in digest.html', file=sys.stderr)
    failures += 1
if headline.lower() not in text.lower():
    print(f'05-plain-text: expected the digest headline "{headline}" in digest.txt', file=sys.stderr)
    failures += 1

if "<" in text:
    print("05-plain-text: found a '<' character in digest.txt -- plain text should have no markup", file=sys.stderr)
    failures += 1

if failures > 0:
    sys.exit(1)

print("05-plain-text: ok")
