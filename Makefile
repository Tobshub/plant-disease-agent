.PHONY: install run test benchmark smoke-test

install:
	pip install -r requirements-app.txt

run:
	python -m app.main --open-browser

test:
	pytest -q

benchmark:
	python -m app.benchmark data/test_images

smoke-test:
	python -m app.smoke_test
