CREATE TABLE IF NOT EXISTS dim_currency (
    currency_key  int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    currency_code char(3) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_key   int  PRIMARY KEY,   -- e.g. 20261221
    full_date  date NOT NULL UNIQUE,
    year       int  NOT NULL,
    month      int  NOT NULL,
    day_name   text NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_rates (
    date_key     int     NOT NULL REFERENCES dim_date (date_key),
    currency_key int     NOT NULL REFERENCES dim_currency (currency_key),
    rate         numeric NOT NULL,
    PRIMARY KEY (date_key, currency_key)
);

INSERT INTO dim_currency (currency_code)
SELECT DISTINCT currency FROM rates
ON CONFLICT (currency_code) DO NOTHING;

INSERT INTO dim_date (date_key, full_date, year, month, day_name)
SELECT DISTINCT
    to_char(rate_date, 'YYYYMMDD')::int,
    rate_date,
    EXTRACT(YEAR FROM rate_date),
    EXTRACT(MONTH FROM rate_date),
    to_char(rate_date, 'Dy')
FROM rates
ON CONFLICT (date_key) DO NOTHING;

INSERT INTO fact_rates (date_key, currency_key, rate)
SELECT to_char(r.rate_date, 'YYYYMMDD')::int, c.currency_key, r.rate
FROM rates r
JOIN dim_currency c ON c.currency_code = r.currency
WHERE r.base = 'EUR'
ON CONFLICT (date_key, currency_key) DO UPDATE SET rate = EXCLUDED.rate;

CREATE OR REPLACE VIEW v_daily_change AS
SELECT
    d.full_date,
    c.currency_code,
    f.rate,
    ROUND(
        (f.rate / LAG(f.rate) OVER (
            PARTITION BY f.currency_key ORDER BY d.full_date
        ) - 1) * 100, 4
    ) AS pct_change
FROM fact_rates f
JOIN dim_date d     ON d.date_key = f.date_key
JOIN dim_currency c ON c.currency_key = f.currency_key;