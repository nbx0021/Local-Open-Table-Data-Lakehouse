.PHONY: setup up down generate ingest transform test lint clean all

setup:
	@echo "Creating local lakehouse storage..."
	mkdir -p lakehouse-raw
	mkdir -p lakehouse-delta
	@echo "Initializing Python environment..."
	uv sync --extra dev

up:
	docker compose up -d

down:
	docker compose down

generate:
	uv run python src/ingestion/generate_stream.py

ingest:
	uv run python src/ingestion/raw_to_delta.py

transform:
	cd dbt_transform && uv run dbt run

test:
	uv run pytest tests/

lint:
	uv run ruff check src/

dbt-test:
	cd dbt_transform && uv run dbt test

clean:
	rm -rf lakehouse-raw/*
	rm -rf lakehouse-delta/*
	rm -rf dbt_transform/target/*
	rm -f lakehouse.db
	rm -f lakehouse.db.wal

all: setup up generate ingest transform