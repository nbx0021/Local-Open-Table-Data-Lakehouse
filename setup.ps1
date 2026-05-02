# IMPORTANT: use current directory
$root = "."

$dirs = @(
    ".github/workflows",
    "dbt_transform/macros",
    "dbt_transform/models/staging",
    "dbt_transform/models/marts/core",
    "dbt_transform/models/marts/finance",
    "dbt_transform/tests",
    "docker/minio",
    "docker/metabase",
    "src/ingestion",
    "src/utils",
    "tests"
)

foreach ($dir in $dirs) {
    New-Item -ItemType Directory -Path (Join-Path $root $dir) -Force | Out-Null
}

$files = @(
    ".github/workflows/dbt_tests.yml",
    ".github/workflows/spark_lint.yml",
    "dbt_transform/models/staging/schema.yml",
    "dbt_transform/models/staging/stg_raw_events.sql",
    "dbt_transform/models/marts/core/schema.yml",
    "dbt_transform/models/marts/core/dim_users.sql",
    "dbt_transform/models/marts/finance/schema.yml",
    "dbt_transform/models/marts/finance/fct_revenue.sql",
    "dbt_transform/dbt_project.yml",
    "dbt_transform/profiles.yml",
    "src/ingestion/__init__.py",
    "src/ingestion/minio_client.py",
    "src/ingestion/raw_to_delta.py",
    "src/utils/__init__.py",
    "src/utils/logger.py",
    "tests/conftest.py",
    "tests/test_raw_to_delta.py",
    ".env.example",
    ".gitignore",
    "docker-compose.yml",
    "Makefile",
    "pyproject.toml",
    "README.md"
)

foreach ($file in $files) {
    $path = Join-Path $root $file
    if (!(Test-Path $path)) {
        New-Item -ItemType File -Path $path | Out-Null
    }
}

Write-Host "✅ Structure created in current folder"