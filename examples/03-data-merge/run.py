"""
03 -- data-merge

Merging JSON data into a template: plain variables ({{ customer.name }}),
a conditional ({% if gift %}), and a loop over line items. The loop
lives inside a real HTML <table> for the line items, so it's wrapped in
<raw> -- see the comment in order.inky for why that's optional here
(defense-in-depth), not required.
"""

import json
import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..")))
import bootstrap  # noqa: E402
import inky  # noqa: E402

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
dist = bootstrap.inky_example("03-data-merge")

with open(os.path.join(THIS_DIR, "order.inky"), encoding="utf-8") as f:
    source = f.read()
with open(os.path.join(THIS_DIR, "data.json"), encoding="utf-8") as f:
    data = json.load(f)

# The 'data' option turns on MiniJinja merging; without it {{ }} / {% %}
# pass through untouched (useful when an ESP does its own merging).
result = inky.build(source, THIS_DIR, data=data)

with open(os.path.join(dist, "order.html"), "w", encoding="utf-8") as f:
    f.write(result.html)

for warning in result.warnings:
    print(f"warning: {warning}", file=sys.stderr)

print(f"order.html: {len(result.html.encode('utf-8'))} bytes")
