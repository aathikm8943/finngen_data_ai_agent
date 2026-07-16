"""
Create DuckDB Analytics Database

Responsibilities
----------------
1. Read all processed parquet files
2. Merge into one analytics table
3. Optimize database
"""

import duckdb
from pathlib import Path

from config import DB_PATH, PROCESSED_DIR


def create_database():

    con = duckdb.connect(DB_PATH)

    print("Connected to DuckDB")

    # Remove old table if rebuilding
    con.execute("""
        DROP TABLE IF EXISTS associations;
    """)

    parquet_files = sorted(PROCESSED_DIR.glob("*.parquet"))

    if not parquet_files:
        raise Exception("No parquet files found.")

    parquet_paths = ",".join(
        [f"'{file.as_posix()}'" for file in parquet_files]
    )

    print(f"Loading {len(parquet_files)} parquet files...")

    con.execute(f"""
        CREATE TABLE associations AS
        SELECT *
        FROM read_parquet([{parquet_paths}]);
    """)

    # Collect statistics for query optimization
    con.execute("ANALYZE associations;")

    total = con.execute("""
        SELECT COUNT(*)
        FROM associations
    """).fetchone()[0]

    print(f"\nLoaded {total:,} records")

    con.close()


if __name__ == "__main__":
    create_database()