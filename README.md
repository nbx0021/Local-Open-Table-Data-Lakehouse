# 🌊 Local Open Table Data Lakehouse

> An **industry-grade**, end-to-end local data lakehouse that simulates modern cloud data infrastructure — built entirely on your laptop. No cloud account required.

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Apache Spark](https://img.shields.io/badge/Apache_Spark-3.5-E25A1C.svg?logo=apache-spark&logoColor=white)](https://spark.apache.org/)
[![Delta Lake](https://img.shields.io/badge/Delta_Lake-3.2-00A4E4.svg)](https://delta.io/)
[![dbt Core](https://img.shields.io/badge/dbt_Core-1.8-FF694B.svg?logo=dbt&logoColor=white)](https://www.getdbt.com/)
[![DuckDB](https://img.shields.io/badge/DuckDB-1.1-FFF000.svg)](https://duckdb.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED.svg?logo=docker&logoColor=white)](https://www.docker.com/)
[![MinIO](https://img.shields.io/badge/MinIO-S3--Compatible-C72E49.svg?logo=minio&logoColor=white)](https://min.io/)
[![Metabase](https://img.shields.io/badge/Metabase-BI_Dashboard-509EE3.svg)](https://www.metabase.com/)
[![Docker Hub](https://img.shields.io/badge/Docker_Hub-nbx0021-2496ED.svg?logo=docker&logoColor=white)](https://hub.docker.com/u/nbx0021)
[![Pytest](https://img.shields.io/badge/Tests-Pytest-0A9EDC.svg?logo=pytest&logoColor=white)](https://docs.pytest.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [What Problem Does It Solve?](#-what-problem-does-it-solve)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Component Breakdown](#-component-breakdown)
- [Data Flow](#-data-flow)
- [Data Models](#-data-models)
- [Project Structure](#-project-structure)
- [Prerequisites](#-prerequisites)
- [Quickstart](#-quickstart)
  - [Method 1: Local Setup (Recommended)](#method-1-local-setup-recommended)
  - [Method 2: Full Docker (No Local Install)](#method-2-full-docker-no-local-install)
  - [Method 3: Docker Hub Pre-built Images](#method-3-docker-hub-pre-built-images)
- [Screenshots](#-screenshots)
- [Testing & Data Quality](#-testing--data-quality)
- [CI/CD Pipeline](#-cicd-pipeline)
- [Cleanup](#-cleanup)
- [FAQ & Troubleshooting](#-faq--troubleshooting)

---

## 🔍 Overview

This project is a **production-grade reference implementation** of the **Medallion Architecture** (Bronze → Silver → Gold), running entirely on a local machine. It models the exact same data engineering patterns used at companies like Databricks, Airbnb, and Netflix — but without any cloud infrastructure costs.

The system ingests synthetic e-commerce data (users, orders, clickstream events), transforms it through multiple quality layers, and serves a fully interactive **business intelligence dashboard** in Metabase.

---

## 🎯 What Problem Does It Solve?

| Challenge | This Project's Solution |
|---|---|
| Cloud data warehouses are expensive to prototype on | DuckDB processes millions of rows locally in milliseconds |
| Proprietary data formats create vendor lock-in | Delta Lake is open-source and runs on any Parquet reader |
| Ad-hoc SQL queries break data integrity | dbt enforces staging → mart conventions with lineage tracking |
| Lack of object storage locally for testing | MinIO provides a fully S3-compatible API on localhost |
| Complex infrastructure setups block learning | Everything runs with a single `docker compose up` |
| Development-to-production parity issues | Containerized with Docker for identical environments |

---

## 🏗️ Architecture

This project implements the **Medallion Architecture** — a data design pattern that organizes data into progressively cleaner layers.

```mermaid
graph LR
    subgraph "1️⃣ Data Generation"
        F["🐍 Faker / Python<br/>(Synthetic Data)"]
    end

    subgraph "2️⃣ Bronze Layer — Raw Storage"
        B["📦 lakehouse-raw/<br/>JSON · CSV"]
    end

    subgraph "3️⃣ Silver Layer — Cleaned Storage"
        S["🥈 lakehouse-delta/silver/<br/>Delta Lake (Parquet + ACID)"]
        S3["🗂️ MinIO<br/>(S3-Compatible Object Store)"]
    end

    subgraph "4️⃣ Gold Layer — Analytical Storage"
        G["🥇 DuckDB<br/>(lakehouse.db)"]
    end

    subgraph "5️⃣ Serving Layer — BI Dashboard"
        M["📊 Metabase<br/>localhost:3000"]
    end

    subgraph "Transformation Engine"
        SP["⚡ PySpark + Delta Engine"]
        DBT["🔧 dbt Core"]
    end

    F -- "Generates 2,000+ records" --> B
    B -- "Spark ingestion + Delta write" --> S
    S <-.-> S3
    S -- "delta_scan() via DuckDB" --> DBT
    DBT -- "SQL models compiled" --> G
    G -- "JDBC / DuckDB driver" --> M
```

### Why This Design?

- **Separation of Compute & Storage**: Files live in `lakehouse-delta/` (simulating S3), Spark handles heavy ingestion, DuckDB handles analytical queries — each tool does what it's best at.
- **Open Table Format (Delta Lake)**: Provides ACID transactions, time-travel queries, schema evolution, and efficient data skipping — all on top of standard Parquet files you can read anywhere.
- **In-Process Analytics with DuckDB**: Eliminates the need for a running database server. DuckDB reads Delta Parquet files directly and serves sub-second query results.
- **Analytics Engineering with dbt**: Enforces a strict `staging → marts` model convention with automated data quality tests and a full dependency graph.
- **Portable Infrastructure**: MinIO replicates the AWS S3 API so your code works identically in local development and cloud production.

---

## 🛠️ Tech Stack

| Category | Technology | Role |
|---|---|---|
| **Language** | Python 3.11+ | Primary programming language |
| **Data Generation** | Faker | Synthetic e-commerce data generation |
| **Processing Engine** | Apache Spark 3.5 + PySpark | Distributed data ingestion & ETL |
| **Open Table Format** | Delta Lake 3.2 | ACID transactions, versioning on Parquet |
| **Object Storage** | MinIO | Local S3-compatible object store |
| **Analytics Engine** | DuckDB 1.1 | Embedded in-process OLAP query engine |
| **Transformation** | dbt Core 1.8 | SQL-based data modelling & lineage |
| **BI Dashboard** | Metabase | Business intelligence & visualisation |
| **Containerization** | Docker + Docker Compose | Service orchestration |
| **Package Manager** | uv | Fast Python dependency management |
| **Testing** | Pytest | Unit & integration test suite |
| **Linting** | Ruff | Fast Python linter/formatter |
| **CI/CD** | GitHub Actions | Automated testing on every PR |

---

## 🔌 Component Breakdown

### 1. Data Generator (`src/ingestion/generate_stream.py`)
Uses the **Faker** library to produce realistic synthetic data:
- **Users**: 100 user profiles with names, emails, and signup dates
- **Orders**: 300 orders linked to users with statuses, amounts, and timestamps
- **Clickstream**: 2,000+ page-view events with session IDs, device types, and timestamps

All data is serialised to `lakehouse-raw/` as **JSON** and **CSV** files.

### 2. Ingestion Engine (`src/ingestion/raw_to_delta.py`)
A **PySpark** job that reads raw files and writes them as **Delta Lake** tables into `lakehouse-delta/silver/`:
- Adds an `ingested_at` metadata timestamp to every record
- Handles schema inference automatically for JSON and CSV
- Writes in **Parquet columnar format** with Delta transaction logs for ACID compliance
- Supports re-runs — Delta's merge semantics prevent duplicate data

### 3. MinIO Object Store
A **Docker container** running MinIO (`minio/minio:latest`) that:
- Exposes the same REST API as Amazon S3
- Serves as the storage backend visible at `http://localhost:9001`
- Stores the raw and Delta Lake files, making them browsable via a web UI

### 4. dbt Transformation Layer (`dbt_transform/`)
**dbt Core** orchestrates the SQL transformation pipeline using **DuckDB** as its execution engine:

| Layer | Model | Description |
|---|---|---|
| **Staging** | `stg_clickstream` | Cleaned clickstream events, casted types |
| **Staging** | `stg_orders` | Cleaned order records with timestamps |
| **Staging** | `stg_users` | Validated user profiles |
| **Marts** | `fct_revenue` | Fact table: orders with revenue amounts |
| **Marts** | `fct_daily_metrics` | Aggregated daily events and user activity |
| **Marts** | `dim_users` | User dimension with lifetime value and order history |

Every staging model reads directly from Delta Lake Parquet files using DuckDB's `delta_scan()` function — no data copying required.

### 5. DuckDB Analytical Layer
**DuckDB** is the "Gold Layer" analytical store:
- Persisted as `dbt_transform/lakehouse.db` — a single portable file
- Reads Delta Lake files in-place with zero ETL using the `delta` extension
- Executes all dbt SQL models and materialises results as views and tables

### 6. Metabase BI Dashboard
A **custom-built Metabase Docker container** with the DuckDB JDBC driver pre-installed:
- Connects directly to `lakehouse.db` mounted from the host
- Provides interactive dashboards for Revenue Analysis, User Growth, and Clickstream Analytics
- Accessible at `http://localhost:3000`

---

## 🔄 Data Flow

```
Step 1: Generate
  Python (Faker) → JSON/CSV files → lakehouse-raw/
                                    ├── users.json
                                    ├── orders.csv
                                    └── clickstream.json

Step 2: Ingest
  PySpark reads lakehouse-raw/ →
  Delta Lake write → lakehouse-delta/silver/
                     ├── users/        (Parquet + _delta_log/)
                     ├── orders/       (Parquet + _delta_log/)
                     └── clickstream/  (Parquet + _delta_log/)

Step 3: Transform
  dbt + DuckDB reads delta_scan('lakehouse-delta/silver/...') →
  Compiles SQL models → writes to lakehouse.db
                         ├── stg_clickstream (view)
                         ├── stg_orders      (view)
                         ├── stg_users       (view)
                         ├── fct_revenue     (table)
                         ├── fct_daily_metrics (table)
                         └── dim_users       (table)

Step 4: Serve
  Metabase reads lakehouse.db via DuckDB JDBC driver →
  Renders interactive dashboards at http://localhost:3000
```

---

## 📐 Data Models

### `fct_revenue`
| Column | Type | Description |
|---|---|---|
| `order_id` | VARCHAR | Unique order identifier (PK) |
| `user_id` | VARCHAR | Foreign key to `dim_users` |
| `amount` | DOUBLE | Revenue amount for the order |
| `status` | VARCHAR | `completed`, `pending`, `cancelled` |
| `order_timestamp` | TIMESTAMP | When the order was placed |
| `order_date` | DATE | Derived date from timestamp |

### `dim_users`
| Column | Type | Description |
|---|---|---|
| `user_id` | VARCHAR | Unique user identifier (PK) |
| `name` | VARCHAR | Full name |
| `email` | VARCHAR | Email address |
| `signup_date` | TIMESTAMP | Account creation date |
| `total_orders` | BIGINT | Lifetime order count |
| `lifetime_value` | DOUBLE | Total revenue generated |
| `first_order_date` | DATE | Date of first order |
| `last_order_date` | DATE | Date of most recent order |
| `days_since_signup` | BIGINT | Age of account in days |

### `fct_daily_metrics`
| Column | Type | Description |
|---|---|---|
| `metric_date` | DATE | The aggregation date |
| `total_events` | BIGINT | Total clickstream events that day |
| `unique_active_users` | BIGINT | Distinct users active that day |
| `total_revenue` | DOUBLE | Total revenue on that day |
| `total_orders` | BIGINT | Number of orders placed |

---

## 📂 Project Structure

```
Local-Open-Table-Data-Lakehouse/
├── .github/
│   └── workflows/           # GitHub Actions CI/CD pipelines
├── docker/
│   ├── metabase/
│   │   ├── Dockerfile       # Custom Metabase image with DuckDB driver
│   │   └── plugins/         # Pre-loaded Metabase driver JARs
│   └── pipeline/
│       └── Dockerfile       # Containerized pipeline runner
├── dbt_transform/
│   ├── models/
│   │   ├── staging/         # Raw-to-clean transformation models
│   │   │   ├── sources.yml  # Delta Lake source definitions
│   │   │   ├── stg_clickstream.sql
│   │   │   ├── stg_orders.sql
│   │   │   └── stg_users.sql
│   │   └── marts/
│   │       ├── core/
│   │       │   └── dim_users.sql
│   │       └── finance/
│   │           ├── fct_revenue.sql
│   │           └── fct_daily_metrics.sql
│   ├── macros/              # Reusable dbt macros
│   ├── tests/               # Custom dbt data tests
│   ├── dbt_project.yml      # dbt project configuration
│   └── profiles.yml         # DuckDB connection profile
├── src/
│   └── ingestion/
│       ├── generate_stream.py  # Synthetic data generator
│       └── raw_to_delta.py     # PySpark Delta Lake ingestion
├── tests/
│   └── test_ingestion.py    # Pytest unit tests
├── images/                  # Project screenshots
├── lakehouse-raw/           # Bronze layer: raw JSON/CSV files
├── lakehouse-delta/         # Silver layer: Delta Lake tables
├── docker-compose.yml       # Service orchestration
├── pyproject.toml           # Python dependencies (uv)
├── Makefile                 # Developer shortcuts
└── .dockerignore            # Docker build optimisation
```

---

## 📦 Prerequisites

### For Local Setup (Method 1)
| Dependency | Version | Install Guide |
|---|---|---|
| Python | 3.11+ | [python.org](https://www.python.org/downloads/) |
| Java (JDK/JRE) | 11+ | Required for PySpark |
| Docker Desktop | Latest | [docker.com](https://www.docker.com/products/docker-desktop/) |
| uv | Latest | `pip install uv` or [astral.sh/uv](https://astral.sh/uv) |

### For Docker-Only Setup (Method 2 & 3)
- **Docker Desktop** only

---

## 🚀 Quickstart

### Method 1: Local Setup (Recommended)

This method runs the data pipeline locally (Python/Spark/dbt on your machine) and only uses Docker for the services (Metabase + MinIO).

**Step 1 — Clone and set up environment**
```bash
git clone https://github.com/nbx0021/local-open-table-data-lakehouse.git
cd local-open-table-data-lakehouse

# Install all Python dependencies
make setup
```

**Step 2 — Start infrastructure services**
```bash
# Starts MinIO (port 9000/9001) and Metabase (port 3000)
make up
```

**Step 3 — Run the full pipeline**
```bash
# Option A: All in one command
make all

# Option B: Step by step
make generate    # Generate 2,000+ fake e-commerce records
make ingest      # Spark ingests JSON/CSV → Delta Lake
make transform   # dbt transforms Delta → DuckDB gold tables
```

**Step 4 — Open the dashboards**
| Service | URL | Credentials |
|---|---|---|
| **Metabase** | http://localhost:3000 | Set up on first visit |
| **MinIO Console** | http://localhost:9001 | admin / password123 |

---

### Method 2: Full Docker (No Local Install)

This method runs the entire pipeline — including Python, Spark, and dbt — inside Docker containers. No local Python or Java installation needed.

```bash
git clone https://github.com/nbx0021/local-open-table-data-lakehouse.git
cd local-open-table-data-lakehouse

# Start all services in the background
docker compose up -d

# Run the full data pipeline inside a container
docker compose --profile pipeline up pipeline

# Access Metabase
# Open http://localhost:3000
```

---

### Method 3: Docker Hub Pre-built Images

Use the pre-built images from Docker Hub — no cloning required for the services.

```bash
# Pull the pre-built Metabase image (with DuckDB driver)
docker pull nbx0021/lakehouse-metabase:latest

# Pull the pre-built Pipeline runner image
docker pull nbx0021/lakehouse-pipeline:latest
```

Or update your `docker-compose.yml` to use the pre-built images directly:

```yaml
services:
  metabase:
    image: nbx0021/lakehouse-metabase:latest
    ports:
      - "3000:3000"
    volumes:
      - ./dbt_transform:/database:ro
      - ./lakehouse-delta:/lakehouse-delta:ro

  pipeline:
    image: nbx0021/lakehouse-pipeline:latest
    volumes:
      - ./lakehouse-raw:/app/lakehouse-raw
      - ./lakehouse-delta:/app/lakehouse-delta
      - ./dbt_transform:/app/dbt_transform
```

---

## 📸 Screenshots

### Metabase Home Dashboard
The Metabase BI dashboard with auto-generated dashboards for each Gold-layer data model.

![Metabase Home](images/metabase.png)

---

### Revenue Analytics (`fct_revenue`)
Order distribution by day of week and hour of day — revealing peak purchase patterns.

![Fct Revenue Dashboard](images/fact_revenue.png)

---

### Clickstream Analytics (`stg_clickstream`)
2,000 clickstream events visualised by ingestion time and event timestamp distribution across the week.

![Clickstream Dashboard](images/clickstream.png)

---

### User Analytics (`dim_users`)
100 total users with growth trends, new signups per month, and lifetime value tracking.

![Dim Users Dashboard](images/dim%20users.png)

---

### Daily Metrics (`fct_daily_metrics`)
Aggregated daily totals for events, active users, and revenue — enabling trend analysis.

![Fct Daily Metrics](images/fct%20daily.png)

---

### MinIO Object Store
Silver layer Delta Lake tables stored as S3-compatible objects, browsable via the MinIO web console.

![MinIO Object Store](images/MinIO.png)

---

## 🧪 Testing & Data Quality

This project is built with production-grade reliability in mind.

### Unit Tests (Pytest)
```bash
make test
```
Spins up a local Spark session and validates:
- Delta table creation and schema correctness
- Ingestion pipeline logic
- Data type casting

### dbt Data Quality Tests
```bash
make dbt-test
```
Automatically runs **13 dbt tests** covering:
- ✅ `not_null` — All primary key columns are populated
- ✅ `unique` — No duplicate `order_id`, `user_id`, or `event_id`
- ✅ `relationships` — Foreign keys in `fct_revenue` reference valid `dim_users`
- ✅ Custom range checks on revenue amounts

### Code Quality (Ruff)
```bash
make lint
```
Fast Python linting with Ruff — checks for style, imports, and common errors.

---

## ⚙️ CI/CD Pipeline

Every Pull Request to `main` triggers a **GitHub Actions** workflow:

```yaml
on: [push, pull_request]
jobs:
  - ruff: Python linting on all source files
  - pytest: Spark unit tests with JVM setup
  - dbt-compile: Validates all dbt model SQL syntax
```

This ensures the pipeline code never breaks silently — every change is validated end-to-end before merging.

---

## 🧹 Cleanup

```bash
# Stop and remove Docker containers
make down

# Delete all generated data (raw files, Delta tables, DuckDB file)
make clean
```

---

## ❓ FAQ & Troubleshooting

**Q: Metabase shows "Cannot open database in read-only mode"**
> The container cannot find the `lakehouse.db` file. Run `make transform` first to generate it, then restart Metabase: `docker compose restart metabase`.

**Q: `dbt run` fails with "Invalid table location" / "Path does not exist"**
> The Delta Lake silver tables haven't been created yet. Run `make ingest` before `make transform`.

**Q: Docker containers fail to start with "mkdir: file exists"**
> This is a Docker Desktop for Windows WSL2 bug. Fix it by running `wsl --shutdown` in PowerShell, then restarting Docker Desktop and running `docker compose up -d`.

**Q: PySpark fails with "Java not found"**
> Install Java 11+ and ensure `JAVA_HOME` is set correctly. Run `java -version` to verify.

**Q: MinIO shows unexpected buckets/folders**
> MinIO displays all directories at its data root as "buckets". The folders `dbt_transform`, `docker`, etc. are expected — they are your project directories. Use `lakehouse-raw` and `lakehouse-delta` for your data.

**Q: How do I re-run the pipeline with fresh data?**
> Run `make clean` to delete all generated data, then `make all` to regenerate everything from scratch.

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Author

**Narendra Bhandari**
- Docker Hub: [hub.docker.com/u/nbx0021](https://hub.docker.com/u/nbx0021)
- GitHub: [@nbx0021](https://github.com/nbx0021)

---

<div align="center">
  <sub>Built by Narendra_Bhandari to demonstrate production-grade data engineering on a laptop.</sub>
</div>