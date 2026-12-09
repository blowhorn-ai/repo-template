.PHONY: check validate validate-generated test

check: validate test

validate:
	python3 scripts/validate.py

validate-generated:
	python3 scripts/validate.py --mode generated

test:
	python3 -m unittest discover -s tests -v
