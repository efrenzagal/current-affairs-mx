"""
db.py
-----
Database connection and insert logic.
Credentials are read from environment variables (set via .env locally,
or GitHub Actions secrets in CI).
"""

import os
import psycopg2
from psycopg2.extras import execute_batch


def get_connection():
    return psycopg2.connect(
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        host=os.environ["DB_HOST"],
        port=os.environ.get("DB_PORT", 5432),
        sslmode="require",  # Supabase requires SSL
    )


INSERT_STATION_STATUS = """
    INSERT INTO station_status (
        station_id,
        num_bikes_available,
        num_bikes_disabled,
        num_docks_available,
        num_docks_disabled,
        is_installed,
        is_renting,
        is_returning,
        last_reported,
        eightd_has_available_keys,
        is_charging
    )
    VALUES (
        %(station_id)s,
        %(num_bikes_available)s,
        %(num_bikes_disabled)s,
        %(num_docks_available)s,
        %(num_docks_disabled)s,
        %(is_installed)s,
        %(is_renting)s,
        %(is_returning)s,
        to_timestamp(%(last_reported)s),
        %(eightd_has_available_keys)s,
        %(is_charging)s
    )
    ON CONFLICT (station_id, last_reported) DO NOTHING;
"""


def _clean_row(s: dict) -> dict:
    """Normalize a raw API station dict to match the DB schema."""
    return {
        "station_id":                s["station_id"],
        "num_bikes_available":       s["num_bikes_available"],
        "num_bikes_disabled":        s["num_bikes_disabled"],
        "num_docks_available":       s["num_docks_available"],
        "num_docks_disabled":        s["num_docks_disabled"],
        "is_installed":              bool(s["is_installed"]),
        "is_renting":                bool(s["is_renting"]),
        "is_returning":              bool(s["is_returning"]),
        "last_reported":             s["last_reported"],  # epoch int → to_timestamp() in SQL
        "eightd_has_available_keys": bool(s.get("eightd_has_available_keys", 0)),
        "is_charging":               bool(s.get("is_charging", 0)),
    }


def insert_station_status(stations: list[dict]) -> int:
    """
    Insert a batch of station status rows.
    Returns the number of rows actually inserted (duplicates silently skipped).
    """
    rows = [_clean_row(s) for s in stations]

    with get_connection() as conn:
        with conn.cursor() as cur:
            before = cur.rowcount  # not reliable across execute_batch, use alternative below
            execute_batch(cur, INSERT_STATION_STATUS, rows, page_size=200)
            inserted = cur.rowcount  # rows affected (DO NOTHING rows = 0 each)

    return max(inserted, 0)
