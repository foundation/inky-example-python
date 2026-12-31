"""
Shared setup for every example's run.py and verify.py.

By default the examples use the `inky-email` package from PyPI, which
`pip install -r requirements.txt` installs. The package needs the Inky
library (libinky) in its folder: see "60-second quick start" in the
README.

To run the suite against a local checkout of Inky, set INKY_LOCAL=1. The
checkout must be a sibling of this repo (../inky). This file then puts
../inky/bindings/python/src first on sys.path, so `import inky` loads the
binding of the checkout and not the installed package. That binding finds
../inky/target/release/libinky.* by itself.

Every example's run.py starts with:

    import os, sys
    sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..")))
    import bootstrap
    import inky

    dist = bootstrap.inky_example("01-quickstart")
"""

import os
import sys

_ROOT = os.path.dirname(os.path.abspath(__file__))

if os.environ.get("INKY_LOCAL", "") not in ("", "0"):
    _INKY_SRC = os.path.normpath(
        os.path.join(_ROOT, "..", "inky", "bindings", "python", "src")
    )
    if not os.path.isdir(_INKY_SRC):
        sys.exit(f"INKY_LOCAL is set, but there is no Inky checkout at {_INKY_SRC}")
    if _INKY_SRC not in sys.path:
        sys.path.insert(0, _INKY_SRC)


def inky_example(name: str) -> str:
    """Return the dist output directory for an example, creating it if needed."""
    path = os.path.join(_ROOT, "dist", name)
    os.makedirs(path, exist_ok=True)
    return path
