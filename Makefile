.PHONY: bootstrap up down test lint seed

bootstrap:
	python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
	python scripts/seed_data.py

up:
	docker compose up --build -d

down:
	docker compose down -v

test:
	pytest -v

lint:
	ruff check src tests

seed:
	python scripts/seed_data.py
