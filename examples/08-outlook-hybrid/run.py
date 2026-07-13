"""
08 -- outlook-hybrid

Building specifically for Outlook desktop: `hybrid=True` switches column
layout from nested tables to div-based columns wrapped in MSO ghost
tables (Outlook needs the table for layout; every other client gets
lighter div markup), and `bulletproof_buttons=True` renders every
<button> as VML (<v:roundrect>) inside an MSO conditional, falling back
to a normal table-based button everywhere else. launch.inky also uses
<outlook>/<not-outlook> directly for a banner that needs genuinely
different markup per client -- see the comment in that file for how the
MSO conditional-comment pair works.
"""

import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..")))
import bootstrap  # noqa: E402
import inky  # noqa: E402

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
dist = bootstrap.inky_example("08-outlook-hybrid")

with open(os.path.join(THIS_DIR, "launch.inky"), encoding="utf-8") as f:
    source = f.read()

result = inky.build(source, THIS_DIR, hybrid=True, bulletproof_buttons=True)

with open(os.path.join(dist, "launch.html"), "w", encoding="utf-8") as f:
    f.write(result.html)

for warning in result.warnings:
    print(f"warning: {warning}", file=sys.stderr)

# Both markers below prove Outlook-specific output actually landed: the
# bulletproof button's VML shape, and at least one MSO conditional comment
# (hybrid columns and the explicit <outlook>/<not-outlook> pair both emit
# these).
mso_count = result.html.count("[if mso]") + result.html.count("[if !mso]")
endif_count = result.html.count("[endif]")

print(f"launch.html: {len(result.html.encode('utf-8'))} bytes")
print(f"MSO conditional opens: {mso_count}, closes: {endif_count}")
print("v:roundrect present: " + ("yes" if "v:roundrect" in result.html else "no"))
