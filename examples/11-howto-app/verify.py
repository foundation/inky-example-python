"""
Smoke test for 11-howto-app. Checks the output of run.py for the markers
of the how-to app: the data is merged, the theme is compiled in, and
every email has a plain text part.
"""

import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..")))
import bootstrap  # noqa: E402

dist = bootstrap.inky_example("11-howto-app")
failures = 0


def read(name: str) -> str:
    path = os.path.join(dist, name)
    if not os.path.isfile(path):
        print(f"11-howto-app: missing {path} -- run examples/11-howto-app/run.py first", file=sys.stderr)
        return ""
    with open(path, encoding="utf-8") as f:
        return f.read()


def expect(condition: bool, message: str) -> None:
    global failures
    if not condition:
        print(f"11-howto-app: {message}", file=sys.stderr)
        failures += 1


welcome = read("welcome.html")
receipt = read("receipt.html")
campaign = read("campaign.html")

# No data tag is left in an email.
for name, html in (("welcome.html", welcome), ("receipt.html", receipt)):
    expect(html != "", f"{name} is empty")
    for tag in ("{{", "{%"):
        expect(tag not in html, f"found un-merged '{tag}' in {name}")
    # The theme color from emails/src/styles/theme.scss.
    expect("#6f4e37" in html, f"expected the theme color #6f4e37 in {name}")

expect("NW-20931" in receipt, "expected the order number NW-20931 in receipt.html")
expect("Sumatra Mandheling" in receipt, "expected the item 'Sumatra Mandheling' in receipt.html (the loop did not run)")
expect(
    "<title>Your receipt for order NW-20931</title>" in receipt,
    "expected <title>Your receipt for order NW-20931</title> in receipt.html (the layout attribute did not take the data)",
)
expect("Priya Patel" in welcome, "expected the customer name 'Priya Patel' in welcome.html")

for name in ("welcome.txt", "receipt.txt"):
    expect(read(name).strip() != "", f"{name} is empty")

# render_body() puts the layout around the body, so the footer is there.
expect(
    'href="https://northwindcoffee.example/unsubscribe/abc123"' in campaign,
    "expected the unsubscribe link of the footer in campaign.html",
)

if failures > 0:
    sys.exit(1)

print("11-howto-app: ok")
