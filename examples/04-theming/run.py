"""
04 -- theming

The exact same template, built twice with a different linked SCSS
theme each time. Two approaches would work here (substitute the href
in the template source, or ship two <link> lines and strip one); this
example substitutes a placeholder, because it makes the one line that
changes between builds explicit at the call site rather than buried in
the template.
"""

import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..")))
import bootstrap  # noqa: E402
import inky  # noqa: E402

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
dist = bootstrap.inky_example("04-theming")

# promo.inky links "../../shared/themes/__THEME__.scss" -- a placeholder,
# not real Inky syntax. Swapping it before each build is what makes the
# two outputs below differ only in theme.
with open(os.path.join(THIS_DIR, "promo.inky"), encoding="utf-8") as f:
    template = f.read()

for theme in ("northwind", "midnight"):
    source = template.replace("__THEME__", theme)
    result = inky.build(source, THIS_DIR)
    out_file = os.path.join(dist, f"promo-{theme}.html")
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(result.html)
    print(f"{os.path.basename(out_file)}: {len(result.html.encode('utf-8'))} bytes")
