import os
import sys

import psycopg

# Each query counts violations: 0 means the check passed
CHECKS = {
    "table is not empty":
        "SELECT CASE WHEN COUNT(*) = 0 THEN 1 ELSE 0 END FROM rates",
    "rates are positive":
        "SELECT COUNT(*) FROM rates WHERE rate <= 0",
    "no base against itself":
        "SELECT COUNT(*) FROM rates WHERE currency = base",
    "no weekend dates":
        "SELECT COUNT(*) FROM rates WHERE EXTRACT(ISODOW FROM rate_date) IN (6, 7)",
    "every date has all currencies": """
        SELECT COUNT(*) FROM (
            SELECT rate_date FROM rates
            GROUP BY rate_date
            HAVING COUNT(*) < (SELECT COUNT(DISTINCT currency) FROM rates)
        ) AS incomplete
    """,
    "fact table matches raw rates":
        "SELECT ABS((SELECT COUNT(*) FROM rates) - (SELECT COUNT(*) FROM fact_rates))",
}


def run_checks():
    failed = 0
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        for name, query in CHECKS.items():
            violations = conn.execute(query).fetchone()[0]
            print("OK  " if violations == 0 else "FAIL", name, violations)
            failed += violations > 0
    return failed


if __name__ == "__main__":
    sys.exit(1 if run_checks() else 0)