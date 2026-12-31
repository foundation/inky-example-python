.PHONY: examples verify libinky

# The Python of the virtual environment, when there is one.
PY := $(shell test -x .venv/bin/python && echo .venv/bin/python || echo python3)

examples:
	$(PY) run_all.py

verify:
	$(PY) run_all.py --verify

# Downloads the Inky library for this system into the folder of the package.
libinky:
	$(PY) install_libinky.py
