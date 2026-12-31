"""
Extract step: pull daily weather for Egyptian cities from Open-Meteo
and save the RAW response untouched (no cleaning here).

Usage:
    python ingestion/extract_weather.py --mode backfill
    python ingestion/extract_weather.py --mode daily
"""
import argparse
import json
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import requests

RAW_DIR = Path("data/raw")

CITIES = {
    "cairo":      (30.0444, 31.2357),
    "alexandria": (31.2001, 29.9187),
    "aswan":      (24.0889, 32.8998),
    "luxor":      (25.6872, 32.6396),
    "hurghada":   (27.2579, 33.8116),
    "sharm":      (27.9158, 34.3300),
    "mansoura":   (31.0409, 31.3785),
    "tanta":      (30.7865, 31.0004),
}

DAILY_VARS = (
    "temperature_2m_max,temperature_2m_min,temperature_2m_mean,"
    "precipitation_sum,wind_speed_10m_max"
)

ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def fetch(url: str, params: dict, retries: int = 5, timeout: int = 30) -> dict:
    """Call the API; retry with exponential backoff if it fails."""
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, params=params, timeout=timeout)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as error:
            print(f"  attempt {attempt}/{retries} failed: {error}")
            if attempt == retries:
                raise
            wait_seconds = min(60, 5 * (2 ** (attempt - 1)))
            print(f"  waiting {wait_seconds}s before retry...")
            time.sleep(wait_seconds)


def build_request(mode: str, lat: float, lon: float, start: str):
    """Return (url, params) depending on the mode."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": DAILY_VARS,
        "timezone": "Africa/Cairo",
    }
    if mode == "backfill":
        end = date.today() - timedelta(days=7)
        params.update({"start_date": start, "end_date": end.isoformat()})
        return ARCHIVE_URL, params
    # daily: last 7 days only (incremental load)
    params.update({"past_days": 7, "forecast_days": 1})
    return FORECAST_URL, params


def save_raw(city: str, mode: str, url: str, params: dict, data: dict) -> Path:
    """Save the response as-is, plus a little metadata about the extraction."""
    folder = RAW_DIR / city
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{mode}_{date.today().isoformat()}.json"
    payload = {
        "city": city,
        "extracted_at": datetime.now(timezone.utc).isoformat(),
        "source_url": url,
        "request_params": params,
        "response": data,
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["backfill", "daily"], default="daily")
    parser.add_argument("--start", default="2024-01-01", help="backfill start date")
    args = parser.parse_args()

    failed = []
    for city, (lat, lon) in CITIES.items():
        print(f"Extracting {city} ({args.mode})...")
        try:
            url, params = build_request(args.mode, lat, lon, args.start)
            data = fetch(url, params)
            path = save_raw(city, args.mode, url, params, data)
            print(f"  saved -> {path}")
        except Exception as error:
            print(f"  FAILED {city}: {error}")
            failed.append(city)
        time.sleep(3.5)  # be polite to the free API

    if failed:
        print(f"\nFailed cities: {failed}")
        return 1  # non-zero exit code => Airflow/GitHub Actions will mark the task as failed
    print("\nAll cities extracted successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
