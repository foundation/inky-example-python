"""
Plain-Python smoke test for src/email_renderer.py -- no test framework,
just assertions and an exit code. Run directly:
`python3 tests/email_renderer_test.py`

Exit 0 = all assertions passed. Exit 1 = at least one failed (message on
stderr).
"""

import glob
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..")))
import bootstrap  # noqa: E402  (adds the inky binding to sys.path)

sys.path.insert(0, os.path.join(os.path.dirname(bootstrap.__file__), "src"))
from email_renderer import EmailRenderer  # noqa: E402
import inky  # noqa: E402

failures = 0


def check(label: str, condition: bool) -> None:
    global failures
    if condition:
        print(f"  ok - {label}")
    else:
        print(f"  FAIL - {label}")
        failures += 1


# template_dir (== base_path passed to inky.build) must sit exactly two
# directories below the repo root, the same depth as examples/NN-name/,
# because shared/layout.html's own includes (e.g.
# "../../shared/includes/header.html") -- and sample.inky's own
# `<layout src="../../shared/layout.html">` -- resolve against that
# original base_path, not against the file's own directory (see SUITE.md
# "Runtime requirements"). tests/fixtures/ is that depth (tests, fixtures);
# the actual template files live one level deeper, in fixtures/templates/,
# so every render() call below passes a "templates/..." relative filename.
THIS_DIR = os.path.dirname(os.path.abspath(__file__))
template_dir = os.path.join(THIS_DIR, "fixtures")
theme_path = os.path.join(THIS_DIR, "fixtures", "theme.scss")
cache_dir = os.path.join(tempfile.gettempdir(), f"inky-example-python-test-cache-{os.getpid()}")

# Clean slate for the cache directory used below.
if os.path.isdir(cache_dir):
    for f in glob.glob(os.path.join(cache_dir, "*")):
        os.remove(f)
    os.rmdir(cache_dir)

# --- 1. Basic render: layout-based template (the real architecture) -------
# This is the regression pin: sample.inky starts with `<layout src="...">`,
# exactly like every real template in this suite (see shared/layout.html
# and examples 09/10). It has NO literal `</head>` of its own -- that tag
# only exists inside the layout file, which the child never sees directly.
# A naive EmailRenderer.render() that injects the theme <link> via a raw
# str.replace("</head>", ...) against the CHILD template source, before the
# layout is resolved, silently matches nothing on a layout-based template --
# so the theme is never compiled in. This assertion (the compiled color
# from the theme, #123abc) fails on that naive approach.
print("1. basic render, layout-based template (data merge, theme color, plain text)")
renderer = EmailRenderer(template_dir, theme_path)
result = renderer.render(
    "templates/sample.inky",
    {"name": "Ada"},
    {"inline_css": True, "framework_css": True},
)

check("html contains the layout document (<html)", "<html" in result.html)
check("html contains merged data value", "Ada" in result.html)
check("html contains compiled theme color (#123abc)", "123abc" in result.html)
check("no literal <link> tag survives (extractor stripped it)", "<link" not in result.html)
check("text is non-null", result.text is not None)
check("no warnings for a clean template", result.warnings == [])

# --- 1b. Basic render: full-document template (no <layout>, has <head>) ---
# Keeps the OTHER _inject_theme_link() branch covered: a template that is
# already a complete document with a literal </head> should still get the
# theme link spliced in before it (the pre-existing, still-correct path).
print("1b. basic render, no-layout template (theme color still present)")
no_layout_result = renderer.render(
    "templates/no-layout.inky",
    {"name": "Ada"},
    {"inline_css": True, "framework_css": True},
)

check("no-layout html contains merged data value", "Ada" in no_layout_result.html)
check("no-layout html contains compiled theme color (#123abc)", "123abc" in no_layout_result.html)
check("no-layout html has no literal <link> tag surviving", "<link" not in no_layout_result.html)

# --- 2. Cache path: second render hits the cache ---------------------------
print("2. cache path (second render with cache_dir hits cache)")
caching_renderer = EmailRenderer(template_dir, theme_path, cache_dir)
first = caching_renderer.render(
    "templates/sample.inky",
    {"name": "Ada"},
    {"inline_css": True, "framework_css": True},
)

cache_files = glob.glob(os.path.join(cache_dir, "*.json"))
check("exactly one cache file written after first render", len(cache_files) == 1)

cache_file = cache_files[0] if cache_files else None
mtime_before = None
if cache_file is not None:
    # Back-date the cache file so a rewrite (i.e. a cache miss) would be detectable.
    back_dated = time.time() - 100
    os.utime(cache_file, (back_dated, back_dated))
    mtime_before = os.path.getmtime(cache_file)

second = caching_renderer.render(
    "templates/sample.inky",
    {"name": "Ada"},
    {"inline_css": True, "framework_css": True},
)
mtime_after = os.path.getmtime(cache_file) if cache_file is not None else None

check("second render returns the same html as the first (from cache)", second.html == first.html)
check("cache file was not rewritten on the second render (cache hit)", mtime_before == mtime_after)
check("still exactly one cache file after second render", len(glob.glob(os.path.join(cache_dir, "*.json"))) == 1)

# --- 3. Failure path: missing include raises InkyBuildError ---------------
print("3. failure path (missing include raises InkyBuildError)")
threw = False
warnings_on_exception = None
try:
    renderer.render("templates/broken.inky")
except inky.InkyBuildError as e:
    threw = True
    warnings_on_exception = e.warnings
check("InkyBuildError is raised for a missing include", threw)
check("InkyBuildError exposes a warnings list", isinstance(warnings_on_exception, list))

# --- cleanup -----------------------------------------------------------
if os.path.isdir(cache_dir):
    for f in glob.glob(os.path.join(cache_dir, "*")):
        os.remove(f)
    os.rmdir(cache_dir)

print()
if failures == 0:
    print("All assertions passed.")
    sys.exit(0)

print(f"{failures} assertion(s) failed.", file=sys.stderr)
sys.exit(1)
