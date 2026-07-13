.PHONY: examples verify

examples:
	python3 run_all.py

verify:
	python3 run_all.py --verify
