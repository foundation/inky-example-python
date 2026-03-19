# Inky Example: Python

A minimal example showing how to use the [Inky](https://github.com/foundation/inky) email framework from Python via the ctypes bindings.

> Requires Inky v2. See [installation instructions](https://github.com/foundation/inky).

## Prerequisites

- Python >= 3.8
- The `libinky` shared library (build from source: `cargo build -p inky-ffi --release`)

## Quick Start

```bash
pip install -r requirements.txt
python build.py
```

## File Structure

```
src/emails/welcome.inky    Source template
data/welcome.json           Sample merge data
dist/                       Built output (generated)
build.py                    Build script
send.py                     Email sending example
```

## Building

`python build.py` transforms the Inky template, generates a merged version with sample data, and creates a plain text version.

## Sending

Edit `send.py` with your SMTP credentials, then:

```bash
python send.py
```

Uses Python's built-in `smtplib`. See comments in `send.py` for ESP alternatives.

## Documentation

- [Getting Started](https://github.com/foundation/inky/blob/develop/docs/getting-started.md)
- [Component Reference](https://github.com/foundation/inky/blob/develop/docs/components.md)
- [Language Bindings](https://github.com/foundation/inky/blob/develop/docs/bindings.md)
