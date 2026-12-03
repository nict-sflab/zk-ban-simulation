#!/usr/bin/env python3
import csv
import sqlite3

from sor.params import AGGREGATION_OUTPUT_FILE, DB_FILE


def main() -> None:
    db = sqlite3.connect(DB_FILE)
    try:
        rows = db.execute("""
            SELECT periodRevoke, periodAuth, COUNT(*)
            FROM events
            GROUP BY periodRevoke, periodAuth
            ORDER BY periodRevoke, periodAuth
        """)
        with open(AGGREGATION_OUTPUT_FILE, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["revocation_date", "authentication_date", "count"])
            writer.writerows(rows)
    finally:
        db.close()
    print(f"wrote: {AGGREGATION_OUTPUT_FILE}")


if __name__ == "__main__":
    main()
