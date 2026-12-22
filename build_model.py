import os
from pathlib import Path

import psycopg

SQL_FILE = Path(__file__).parent / "sql" / "star_schema.sql"


def build_model():
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        conn.execute(SQL_FILE.read_text())


if __name__ == "__main__":
    build_model()
    print("star schema built")