.PHONY: demo data test api build
demo: build
	python scripts/start_demo.py
data:
	python -m pipelines.build
build:
	npm run build
api:
	uvicorn backend.app:app --host 127.0.0.1 --port 8000
test:
	python -m unittest discover -s tests -v
	node --experimental-strip-types scripts/test_frontend.mts
	npm run test:postgres
	npm run lint
	npm run build
