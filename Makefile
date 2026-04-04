run:
	uvicorn app.main:app --reload

test:
	python -m pytest -q

docker-build:
	docker compose build

docker-run:
	docker compose up
