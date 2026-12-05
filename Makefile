.PHONY: ingest run test
ingest:
	python -m ord.ingest
run:
	python -m ord.pipeline
test:
	python -m pytest -q tests
