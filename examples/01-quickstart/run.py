"""
01 -- quickstart

The smallest possible thing Inky does: turn responsive-grid markup
(<container>, <row>, <column>, <button>, ...) into the table-based HTML
email clients actually render. One call, no layout, no theme, no data.
"""

import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..")))
import bootstrap  # noqa: E402
import inky  # noqa: E402

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
dist = bootstrap.inky_example("01-quickstart")

# The whole template: a shipping-notice snippet with one button component.
with open(os.path.join(THIS_DIR, "template.inky"), encoding="utf-8") as f:
    source = f.read()

# inky.transform() is the bare component-to-table conversion -- no layout
# resolution, no SCSS, no data merge. It's the one call this example uses.
html = inky.transform(source)

with open(os.path.join(dist, "output.html"), "w", encoding="utf-8") as f:
    f.write(html)

# The <button> component alone expands into several lines of nested table
# markup (bulletproof <table class="button">), so the transformed output
# is noticeably larger than the source even for a tiny template.
print(f"template.inky: {len(source.encode('utf-8'))} bytes")
print(f"output.html:   {len(html.encode('utf-8'))} bytes")
