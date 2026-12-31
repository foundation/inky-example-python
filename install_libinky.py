#!/usr/bin/env python3
"""
Downloads the Inky library (libinky) for this system and puts it in the
folder of the installed `inky` package.

The `inky-email` package on PyPI is Python code only. The engine is a
native library that each release of Inky has on GitHub. This script does
the same as the `curl ... | tar xz` command in the README, for the system
it runs on, and it checks the download against the release's
SHA256SUMS.txt.

Run it with the Python that has the package:

    .venv/bin/python install_libinky.py
"""

from __future__ import annotations

import hashlib
import io
import os
import platform
import sys
import tarfile
import urllib.request

import inky

RELEASES = "https://github.com/foundation/inky/releases/download"


def target() -> tuple[str, str]:
    """The name of this system in the release files, and the library file."""
    machine = platform.machine().lower()
    arch = {"arm64": "aarch64", "aarch64": "aarch64", "x86_64": "x86_64", "amd64": "x86_64"}.get(machine)
    system = platform.system()

    if arch and system == "Darwin":
        return f"{arch}-apple-darwin", "libinky.dylib"
    if arch and system == "Linux":
        # Alpine Linux uses musl in place of glibc.
        libc = "gnu" if platform.libc_ver()[0] == "glibc" else "musl"
        return f"{arch}-unknown-linux-{libc}", "libinky.so"
    if arch == "x86_64" and system == "Windows":
        return "x86_64-pc-windows-msvc", "inky.dll"

    sys.exit(f"There is no Inky library for {system} {machine}. Build it from source: see the README.")


def download(url: str) -> bytes:
    with urllib.request.urlopen(url) as response:
        return response.read()


def main() -> int:
    name, library = target()
    archive = f"libinky-{name}.tar.gz"
    # Take the release with the same version as the package.
    release = f"{RELEASES}/v{inky.__version__}"

    print(f"Downloading {release}/{archive}")
    data = download(f"{release}/{archive}")

    sums = download(f"{release}/SHA256SUMS.txt").decode("utf-8")
    expected = {line.split()[1]: line.split()[0] for line in sums.splitlines() if line.strip()}
    if hashlib.sha256(data).hexdigest() != expected.get(archive):
        sys.exit(f"The checksum of {archive} does not match SHA256SUMS.txt. Nothing was installed.")

    # The archive has one file. Take only that file, by its name.
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        members = [m for m in tar.getmembers() if m.isfile() and m.name == library]
        if not members:
            sys.exit(f"{archive} has no file named {library}.")
        content = tar.extractfile(members[0]).read()

    path = os.path.join(os.path.dirname(os.path.abspath(inky.__file__)), library)
    with open(path, "wb") as f:
        f.write(content)

    print(f"Wrote {path}")
    print(f"Inky {inky.version()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
