# Inky Example Suite: Python

Eleven runnable, numbered examples showing how to use the [Inky](https://github.com/foundation/inky)
email framework from Python, via the [`inky-email`](https://pypi.org/project/inky-email/)
package — from the smallest possible transform up to a
transactional-email capstone, a Jinja2/Total-CMS-style integration, and
the app from the how-to page [Inky with Python](https://github.com/foundation/inky/blob/develop/docs/python.md).

This is a Stage C port of the flagship [PHP example suite](https://github.com/foundation/inky-example-php):
the same examples, against the same required output markers, defined
language-neutrally in that repo's `SUITE.md`.

> Requires Inky v2. See the main [inky](https://github.com/foundation/inky) repo.

## Requirements

- Python >= 3.9
- The `inky-email` package and `Jinja2`, both installed via
  `requirements.txt`. Jinja2 is used only by example 10.
- The Inky library `libinky`. The package on PyPI is Python code only and
  does not include it. You download it one time, into the folder of the
  package (see the quick start).

You do not need Rust or a checkout of Inky.

The package is named `inky-email`, and you import it as `inky`. The
package named `inky` on PyPI is another project, so do not install both.

## 60-second quick start

```bash
git clone https://github.com/foundation/inky-example-python.git
cd inky-example-python
python3 -m venv .venv                             # avoids PEP 668 "externally managed environment" on Homebrew Python
.venv/bin/pip install -r requirements.txt         # installs inky-email and Jinja2

# The Inky library, here for a Mac with Apple silicon:
curl -L https://github.com/foundation/inky/releases/download/v2.0.0-beta.14/libinky-aarch64-apple-darwin.tar.gz \
  | tar xz -C "$(.venv/bin/python -c 'import inky, os; print(os.path.dirname(inky.__file__))')"

.venv/bin/python run_all.py --verify              # runs every examples/*/run.py, writes dist/, checks every output for its required markers
```

For another system, change the name of the file in the `curl` command.
[Inky with Python](https://github.com/foundation/inky/blob/develop/docs/python.md#the-inky-library)
lists the files. Or let the helper do this step: it picks the file for
your system and checks it against the release's `SHA256SUMS.txt`.

```bash
.venv/bin/python install_libinky.py
```

`.venv/bin/python run_all.py --verify` prints `ok` for all eleven examples.
Without `--verify` it only runs them. Output lands in `dist/NN-name/`
(gitignored).

(A `Makefile` is also provided: `make libinky` runs the helper, and
`make examples` / `make verify` run the suite. It uses `.venv/bin/python`
when there is a `.venv`.)

A new virtual environment has no library, and `pip install --upgrade`
does not change it. Run the download step again after either one, with
the release that has the same version as the package.

## Run against a local Inky checkout

For work on Inky itself. Check this repo out as a sibling of `inky/`,
build the library there, and set `INKY_LOCAL=1`:

```bash
cd ../inky && cargo build -p inky-ffi --release   # build libinky once
cd ../inky-example-python
INKY_LOCAL=1 .venv/bin/python run_all.py --verify
```

With `INKY_LOCAL=1`, `bootstrap.py` puts `../inky/bindings/python/src`
first on `sys.path`, so `import inky` loads the binding of the checkout
and not the installed package. That binding finds
`../inky/target/release/libinky.*` by itself. The virtual environment
then needs only Jinja2.

## The eleven examples

| # | Name | Teaches |
|---|------|---------|
| [01-quickstart](examples/01-quickstart) | quickstart | The smallest possible thing Inky does: `transform` turns a `<button>` into table markup, no layout or data involved. |
| [02-build-pipeline](examples/02-build-pipeline) | build-pipeline | The full build pipeline in one call: shared layout + includes + a linked SCSS theme, all resolved and inlined. |
| [03-data-merge](examples/03-data-merge) | data-merge | Merging JSON data into a template: variables, a conditional, and a loop rendered as real `<tr>` rows. |
| [04-theming](examples/04-theming) | theming | Building the identical template twice with a different linked SCSS theme each time. |
| [05-plain-text](examples/05-plain-text) | plain-text | Deriving a plain-text alternative alongside the HTML for multipart transactional email. |
| [06-validate-gate](examples/06-validate-gate) | validate-gate | Using `validate` as a pre-send CI gate: block on errors, let warnings through. |
| [07-migrate](examples/07-migrate) | migrate | Upgrading a v1 Inky template to v2 syntax programmatically, with a reviewable change report. |
| [08-outlook-hybrid](examples/08-outlook-hybrid) | outlook-hybrid | Building for Outlook desktop: hybrid column layout, bulletproof VML buttons, `<outlook>`/`<not-outlook>` branching. |
| [09-transactional](examples/09-transactional) | transactional (capstone) | A real three-email transactional set (welcome, receipt, password reset) built through `EmailRenderer`, a small production-shaped service class. |
| [10-twig-cms](examples/10-twig-cms) | twig-cms | Integrating Inky into a Jinja2-based CMS (mirroring a Twig-based CMS like Total CMS): both valid processing orders, timed, plus the one `<raw>` rule that makes the fast path safe. |
| [11-howto-app](examples/11-howto-app) | howto-app | The app from the how-to page [Inky with Python](https://github.com/foundation/inky/blob/develop/docs/python.md): the Northwind Coffee email project (one theme, one layout, one file for each email) and the page's `EmailRenderer` class, with `render()` and `render_body()`. |

Run any single example directly, e.g. `.venv/bin/python examples/03-data-merge/run.py` —
every `run.py` is a self-contained, top-to-bottom tutorial with comments at
each decision point.

## For Total CMS / CMS integrators

If you're wiring Inky into a Jinja2- or Twig-based CMS (Total CMS or
similar), start at [09-transactional](examples/09-transactional) to see
the production-shaped `EmailRenderer` wrapper (`src/email_renderer.py`),
then read [10-twig-cms](examples/10-twig-cms) for the CMS-specific
question: should the template engine or Inky run first? Both orders are
implemented, timed, and proven to agree — see that example's `run.py` and
`newsletter.inky.jinja2`'s header comment for the full trade-off,
including the one `<raw>`-plus-`inline_css=False` rule that makes the
faster, build-once-per-template order safe.

## Layout

```
requirements.txt         inky-email + Jinja2 (example 10 only)
install_libinky.py       downloads the Inky library for your system into the folder of the package
bootstrap.py             inky_example() dist-dir helper, shared by every run.py; INKY_LOCAL=1 switches to a local Inky checkout
src/email_renderer.py    small production-shaped render/theme/cache wrapper (example 09; the pattern example 10 adapts for a Jinja2 CMS)
shared/                  brand layout, includes, SCSS themes used by examples 01-08
examples/NN-name/        one directory per example: run.py (tutorial) + verify.py (smoke test)
examples/11-howto-app/   also holds emails/ (the email project of the how-to page) and app/mail.py (its EmailRenderer)
dist/                    build output (generated, gitignored)
run_all.py               runs every example (python run_all.py [--verify])
Makefile                 make libinky / make examples / make verify
send.py                  multipart send demo reading example 05's output
tests/                   plain-Python smoke test for src/email_renderer.py
```

## Running the EmailRenderer smoke test

```bash
.venv/bin/python tests/email_renderer_test.py
```

## Documentation

- [Getting Started](https://github.com/foundation/inky/blob/develop/docs/getting-started.md)
- [Inky with Python](https://github.com/foundation/inky/blob/develop/docs/python.md)
- [Component Reference](https://github.com/foundation/inky/blob/develop/docs/components.md)
- [Language Bindings](https://github.com/foundation/inky/blob/develop/docs/bindings.md)
