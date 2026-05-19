"""
fetch.py
--------
Hits the Ecobici GBFS API and returns clean station status data.
No database logic here — just the API call and light normalization.
"""

import requests

STATION_STATUS_URL = "https://gbfs.mex.lyftbikes.com/gbfs/en/station_status.json"
STATION_INFO_URL   = "https://gbfs.mex.lyftbikes.com/gbfs/en/station_information.json"


def get_station_status() -> list[dict]:
    """Fetch current station status. Returns a list of station dicts."""
    response = requests.get(STATION_STATUS_URL, timeout=10)
    response.raise_for_status()
    return response.json()["data"]["stations"]


def get_station_info() -> list[dict]:
    """Fetch static station metadata. Use to refresh station_metadata table."""
    response = requests.get(STATION_INFO_URL, timeout=10)
    response.raise_for_status()
    return response.json()["data"]["stations"]
