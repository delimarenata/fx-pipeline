# fx-pipeline

A small Python pipeline that loads ECB exchange rates into PostgreSQL, checks data quality and models the data as a star schema. It is orchestrated with Airflow and runs locally in Docker Compose.

```
Frankfurter API -> load.py -> PostgreSQL (rates) -> checks.py
                   (orchestrated by Airflow, in Docker Compose)
                                  |
                                  +-> star schema (sql/star_schema.sql)
```

## What it does

- Fetches daily ECB rates (base: EUR) from the [Frankfurter API](https://frankfurter.dev).
- Loads incrementally: it reads the latest date in `rates` and fetches from three days earlier. On an empty table it starts on 2026-10-01.
- Upserts on `(rate_date, base, currency)`, so reruns do not create duplicates.
- Runs data quality checks after each load.
- Builds a star schema with a daily percentage change view.

## Requirements

- Python 3
- Docker with Docker Compose
- DBeaver or any SQL client (optional)

## How to run

Start PostgreSQL and Airflow (local development passwords only):

```bash
docker-compose up -d --build   # or: docker compose up -d --build
```

Install the Python dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a local `.env` file (ignored by Git), only once:

```bash
echo 'export DATABASE_URL="postgresql://postgres:dev@localhost:5433/postgres"' > .env
```

Load it in every new terminal, then run the pipeline and the data checks:

```bash
source .env
python load.py
python checks.py
```

Check the result:

```sql
SELECT rate_date, COUNT(*) FROM rates GROUP BY rate_date ORDER BY rate_date DESC;
```

## Orchestration

Open http://localhost:8080 after starting the containers. The `admin` password is shown in `docker-compose logs airflow`.

The `fx_pipeline` DAG runs `load` and then `check` on weekdays at 17:00 UTC, with 2 retries. Airflow runs in standalone mode, for local development only.

## Data quality checks

`checks.py` verifies that the table is not empty, rates are positive, there are no weekend dates or base-to-base rows, and every date has all currencies. It exits with code 1 if any check fails.

## Data model

Star schema built from the raw `rates` table (`sql/star_schema.sql`):

- `dim_currency`: one row per currency
- `dim_date`: one row per date, with year, month and day name
- `fact_rates`: one row per date per currency (the base is always EUR)
- `v_daily_change`: view with the daily percentage change, using `LAG`

The grain of `fact_rates` is enforced by its primary key `(date_key, currency_key)`.

Build or refresh the model:

```bash
docker-compose exec -T postgres psql -U postgres -v ON_ERROR_STOP=1 < sql/star_schema.sql
```

## Design decisions

- **Composite primary key:** one rate per date, base and currency.
- **Upsert:** running the load again updates existing rows instead of failing or duplicating them.
- **Incremental load with overlap:** the three-day overlap is safe because the upsert is idempotent, and it picks up late corrections.
- **Connection string in an environment variable:** the database can change without changing the code.
- **Base currency excluded:** data profiling showed EUR quoted against itself, so it is filtered out in the transformation.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

The unit tests cover the row transformation and the start-date logic. The data checks in `checks.py` run against the database.

## Current limitations

- The star schema is built by running the SQL script manually; it is not an Airflow task yet.
- Airflow runs in standalone mode, for local development only.
- No continuous integration yet.

## Releases and roadmap

- **v1.0:** API to PostgreSQL with an idempotent load, plus a unit test
- **v1.1:** historical backfill and data quality checks
- **v2.0:** Airflow orchestration with Docker Compose
- **Unreleased:** incremental load and star schema
- **Planned:** star schema as an Airflow task, GitHub Actions CI, architecture diagram

## License

All rights reserved. This repository is a portfolio sample: you may read it and run it locally, but not reuse it without permission. See `LICENSE`.
