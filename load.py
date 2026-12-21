import os
import psycopg

from extract import fetch_rates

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


def load_rates(data):
    rows = to_rows(data)
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        with conn.cursor() as cur:
            cur.execute(CREATE_TABLE)
            cur.executemany(UPSERT, rows)
    return len(rows)


if __name__ == "__main__":
    print(load_rates(fetch_rates()), "rows loaded")