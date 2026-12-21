# Frankfurter API -> load.py -> PostgreSQL -> checks.py

                   (orchestrated by Airflow, in Docker Compose)

A small Python pipeline that loads ECB exchange rates into PostgreSQL.

```
Frankfurter API  ->  Python (extract.py, load.py)  ->  PostgreSQL (rates table)
```

## What it does

- Fetches the latest published rates (base: EUR) from the [Frankfurter API](https://frankfurter.dev).
- Creates the `rates` table if it does not exist.
- Upserts on `(rate_date, base, currency)`, so reruns do not create duplicates.

## Requirements

- Python 3
- Docker
- Postgress or Sql
- Dbeaver (optional)

## How to run

Start PostgreSQL (local development password only):

docker-compose up -d --wait # or: docker compose up -d --wait

```bash
docker run --name fx-postgres -e POSTGRES_PASSWORD=dev -p 5433:5432 -d postgres:17
```

Install the dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Load the rates:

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
SELECT rate_date, COUNT(*) FROM rates GROUP BY rate_date;
```

## Orchestration

Run `docker-compose up -d --build` and open http://localhost:8080.
The `admin` password is shown in `docker-compose logs airflow`.

The `fx_pipeline` DAG runs `load` and then `check` on weekdays at 17:00 UTC,
with 2 retries. Airflow runs in standalone mode, for local development only.

## Data quality checks

`checks.py` verifies that the table is not empty, rates are positive,
there are no weekend dates or base-to-base rows, and every date has all currencies.
It exits with code 1 if any check fails.

## Design decisions

- **Composite primary key:** one rate per date, base and currency.
- **Upsert:** running the load again updates existing rows instead of failing or duplicating them.
- **Connection string in an environment variable:** the database can change without changing the code.
- \*\*No scheduling or retries yet

## Current limitations

- Loads only the latest rates, with no historical backfill.
- The start date is fixed in the code. No scheduling or retries yet.
- The start date is fixed in the code. Scheduling only works while the local containers are running.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## Roadmap

- **v1.0:** API to PostgreSQL with an idempotent load, plus tests
- **v2.0:** historical data, orchestration with Airflow, data quality checks
- **v3.0:** Azure (managed PostgreSQL and Data Factory)
