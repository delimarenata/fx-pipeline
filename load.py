import os
from datetime import date, timedelta

import psycopg

from extract import fetch_rates

DEFAULT_START = "2026-10-01"
LOOKBACK_DAYS = 3

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS rates (
    rate_date date    NOT NULL,
    base      char(3) NOT NULL,
    currency  char(3) NOT NULL,
    rate      numeric NOT NULL,
    PRIMARY KEY (rate_date, base, currency)
)
"""

UPSERT = """
INSERT INTO rates (rate_date, base, currency, rate)
VALUES (%s, %s, %s, %s)
ON CONFLICT (rate_date, base, currency)
DO UPDATE SET rate = EXCLUDED.rate
"""


def to_rows(data):
    return [
        (r["date"], r["base"], r["quote"], r["rate"])
        for r in data
        if r["quote"] != r["base"]
    ]


def next_start(last_date: date | None) -> str:
    if last_date is None:
        return DEFAULT_START
    return (last_date - timedelta(days=LOOKBACK_DAYS)).isoformat()


def run():
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        conn.execute(CREATE_TABLE)
        last_date = conn.execute("SELECT MAX(rate_date) FROM rates").fetchone()[0]
        start = next_start(last_date)
        rows = to_rows(fetch_rates(start))
        with conn.cursor() as cur:
            cur.executemany(UPSERT, rows)
    return start, len(rows)


if __name__ == "__main__":
    start, count = run()
    print(f"{count} rows loaded since {start}")