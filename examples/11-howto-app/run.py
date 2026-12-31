"""
11 -- howto-app

The app from the how-to page "Inky with Python", running:
https://github.com/foundation/inky/blob/develop/docs/python.md

emails/ is the Northwind Coffee email project of that page: one theme,
one layout with a header and a footer, and one small file for each email.
It is the folder that `inky init` makes, so `inky serve` in emails/ gives
a live preview of the same files.

app/mail.py is the EmailRenderer class of the page, as printed there. It
is a different class from this suite's src/email_renderer.py (example
09). The layout links the theme, so the class does not inject it, and it
has no cache.
"""

import json
import os
import sys

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(THIS_DIR, "..", "..")))
import bootstrap  # noqa: E402

# The page imports the class as `app.mail`, from the folder of the app.
sys.path.insert(0, THIS_DIR)
from app.mail import EmailRenderer  # noqa: E402

dist = bootstrap.inky_example("11-howto-app")
emails_root = os.path.join(THIS_DIR, "emails")

# One renderer for the whole app. Its folder is emails/src/emails, and
# every path in a template is relative to that folder. So the layout is
# "../layouts/default.html" in every file, also in a partial that sits in
# another folder.
renderer = EmailRenderer(os.path.join(emails_root, "src", "emails"))

# An email that is a file. render("receipt", data) builds receipt.inky.
# The data here is the sample data of the preview: data/receipt.json goes
# with receipt.inky. A real app gives the same keys from its own records.
for name in ("welcome", "receipt"):
    with open(os.path.join(emails_root, "data", f"{name}.json"), encoding="utf-8") as f:
        data = json.load(f)

    result = renderer.render(name, data)

    with open(os.path.join(dist, f"{name}.html"), "w", encoding="utf-8") as f:
        f.write(result.html)
    # The renderer always asks for plain text, so result.text is never None.
    with open(os.path.join(dist, f"{name}.txt"), "w", encoding="utf-8") as f:
        f.write(result.text)

    print(
        f"{name}: {len(result.html.encode('utf-8'))} bytes of HTML, "
        f"{len(result.text.encode('utf-8'))} bytes of text"
    )

# An email that is not a file. The body is a string, such as a newsletter
# that a person writes in an admin screen. render_body() puts the layout
# around it, so it gets the theme, the header and the footer of every
# other email. Build only a body that you trust: a template can name any
# file that the Python process can read.
body = """<row>
  <column>
    <h1>Hi {{ first_name }}, the Kenya AA is back</h1>
    <p>We roast the first batch on Friday. Subscribers get it one week early.</p>
    <button href="https://northwindcoffee.example/shop/kenya-aa">See the coffee</button>
  </column>
</row>"""

result = renderer.render_body(
    body,
    "The Kenya AA is back",
    {
        "first_name": "Priya",
        "unsubscribe_url": "https://northwindcoffee.example/unsubscribe/abc123",
    },
)

with open(os.path.join(dist, "campaign.html"), "w", encoding="utf-8") as f:
    f.write(result.html)

print(f"campaign: {len(result.html.encode('utf-8'))} bytes of HTML")
