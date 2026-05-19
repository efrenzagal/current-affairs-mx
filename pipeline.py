"""
pipeline.py
-----------
Entry point. Fetches station status from the Ecobici/Lyft GBFS API
and inserts new rows into Supabase (Postgres). Run directly or via
GitHub Actions cron.
"""

import logging
import sys
from fetch import get_station_status
from db import insert_station_status

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger(__name__)


def main():
    log.info("Starting Ecobici pipeline...")

    stations = get_station_status()
    log.info(f"Fetched {len(stations)} stations from API.")

    inserted = insert_station_status(stations)
    log.info(f"Inserted {inserted} new rows (duplicates skipped).")

    log.info("Pipeline complete.")


if __name__ == "__main__":
    main()
