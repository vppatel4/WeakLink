"""Run one or more .sql files in order. Each file succeeds fully or changes nothing.

Usage: python python/run_sql.py sql/01_staging.sql sql/03_star_schema.sql
"""
import sys

from db import ROOT, get_engine


def main():
    engine = get_engine()
    for name in sys.argv[1:]:
        with engine.begin() as conn:
            conn.exec_driver_sql((ROOT / name).read_text(encoding="utf-8"))
        print(f"Ran {name}")


if __name__ == "__main__":
    main()
