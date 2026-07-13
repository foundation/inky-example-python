"""
05 -- plain-text

Every transactional/marketing email should ship with a plain-text
alternative for clients that prefer it (and for spam filters that
penalize HTML-only mail). The 'plain_text' option asks inky.build() to
derive one from the same source, alongside the HTML.
"""

import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..")))
import bootstrap  # noqa: E402
import inky  # noqa: E402

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
dist = bootstrap.inky_example("05-plain-text")

with open(os.path.join(THIS_DIR, "digest.inky"), encoding="utf-8") as f:
    source = f.read()

result = inky.build(source, THIS_DIR, plain_text=True)

with open(os.path.join(dist, "digest.html"), "w", encoding="utf-8") as f:
    f.write(result.html)

# With plain_text enabled, result.text holds the derived plain-text
# version -- the same content, tags and styling stripped, ready to be the
# text/plain part of a multipart email (see send.py in the repo root).
with open(os.path.join(dist, "digest.txt"), "w", encoding="utf-8") as f:
    f.write(result.text)

print(f"digest.html: {len(result.html.encode('utf-8'))} bytes")
print(f"digest.txt:  {len(result.text.encode('utf-8'))} bytes")
