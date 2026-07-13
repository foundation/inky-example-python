"""
09 -- transactional (capstone)

A realistic three-email transactional set for Northwind Coffee -- welcome,
receipt, password reset -- built with EmailRenderer (src/email_renderer.py)
instead of raw inky.build() calls. This is the shape a real app uses:
one shared theme, one template directory, JSON data per email, and a
build-shell cache so re-rendering the same email (e.g. a retried send)
skips redoing the work.

Run this file twice in a row to see the cache take effect on the second
pass -- `make examples`/`make verify` already does, via run_all.py and
verify.py respectively.
"""

import glob
import json
import os
import sys

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(THIS_DIR, "..", ".."))
sys.path.insert(0, ROOT)
import bootstrap  # noqa: E402

sys.path.insert(0, os.path.join(ROOT, "src"))
from email_renderer import EmailRenderer  # noqa: E402

dist = bootstrap.inky_example("09-transactional")
cache_dir = os.path.join(THIS_DIR, "cache")

# This emails/ dir is the convention: what you'd point Total CMS (or any
# real CMS) at -- one self-contained base_path, everything under it
# root-relative (layouts/, themes/, includes/ -- see emails/layouts/main.html
# for the resolution rule), no traversal outside the tree at all. It's the
# same base_path EmailRenderer's template_dir doubles as for inky.build();
# template filenames passed to .render() below are therefore bare
# "....inky" names, relative to emails/ itself, not a "templates/" prefix.
renderer = EmailRenderer(
    os.path.join(THIS_DIR, "emails"),
    os.path.join(THIS_DIR, "emails", "themes", "northwind.scss"),
    cache_dir,
)

emails = [
    {"name": "welcome", "template": "welcome.inky", "data": "data/welcome.json"},
    {"name": "receipt", "template": "receipt.inky", "data": "data/receipt.json"},
    {"name": "password-reset", "template": "password-reset.inky", "data": "data/password-reset.json"},
]

summary = []
total_warnings = 0

for email in emails:
    with open(os.path.join(THIS_DIR, email["data"]), encoding="utf-8") as f:
        data = json.load(f)

    # EmailRenderer doesn't report cache hit/miss directly, so detect it
    # from the outside: a cache HIT reads an existing file and writes
    # nothing new, so the cache directory's file count won't change.
    before = len(glob.glob(os.path.join(cache_dir, "*.json")))
    result = renderer.render(email["template"], data)
    after = len(glob.glob(os.path.join(cache_dir, "*.json")))
    cache_status = "miss (built + cached)" if after > before else "hit (served from cache)"

    with open(os.path.join(dist, email["name"] + ".html"), "w", encoding="utf-8") as f:
        f.write(result.html)
    with open(os.path.join(dist, email["name"] + ".txt"), "w", encoding="utf-8") as f:
        f.write(result.text)

    warning_count = len(result.warnings)
    total_warnings += warning_count

    total_bytes = len(result.html.encode("utf-8")) + len(result.text.encode("utf-8"))
    summary.append((email["name"], total_bytes, warning_count, cache_status))

print(f"{'Email':<18}{'Bytes':<10}{'Warnings':<10}Cache")
for name, num_bytes, warnings, cache_status in summary:
    print(f"{name:<18}{str(num_bytes):<10}{str(warnings):<10}{cache_status}")

print(f"\ntotal warnings: {total_warnings}")
