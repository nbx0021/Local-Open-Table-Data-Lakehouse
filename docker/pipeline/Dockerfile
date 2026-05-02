FROM python:3.11-slim

# Install Java (required for PySpark) and curl/make
RUN apt-get update && \
    apt-get install -y default-jre curl make && \
    rm -rf /var/lib/apt/lists/*

# Install uv package manager
RUN curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR=/usr/local/bin sh

WORKDIR /app

# Copy dependency files first for caching
COPY pyproject.toml uv.lock README.md ./

# Install dependencies
RUN uv sync --extra dev

# Copy the rest of the project
COPY . .

# Run the pipeline (skip docker compose up)
CMD ["bash", "-c", "make setup && make generate && make ingest && make transform && make dbt-test"]
