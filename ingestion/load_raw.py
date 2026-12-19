"""
Load step: read raw JSON files from data/raw and load them into DuckDB (schema: raw).
No cleaning here. We only flatten arrays into rows and keep metadata.
Safe to re-run: each file is deleted-then-inserted (idempotent).

Usage:
    python ingestion/load_raw.py
"""
import json
import sys
from pathlib import Path

import duckdb
import pandas as pd

RAW_DIR = Path("data/raw")
DB_PATH = "weather.duckdb"

CREATE_TABLE = """
create table if not exists raw.weather_daily (
    city              varchar,
    weather_date      varchar,
    temp_max          double,
    temp_min          double,
    temp_mean         double,
    precipitation_sum double,
    wind_speed_max    double,
    extract_mode      varchar,
    extracted_at      varchar,
    source_file       varchar
)
"""


def file_to_dataframe(path: Path) -> pd.DataFrame:
    payload = json.loads(path.read_text(encoding="utf-8"))
    daily = payload["response"]["daily"]
    return pd.DataFrame({
        "city": payload["city"],
        "weather_date": daily["time"],
        "temp_max": daily["temperature_2m_max"],
        "temp_min": daily["temperature_2m_min"],
        "temp_mean": daily["temperature_2m_mean"],
        "precipitation_sum": daily["precipitation_sum"],
        "wind_speed_max": daily["wind_speed_10m_max"],
        "extract_mode": path.name.split("_")[0],
        "extracted_at": payload["extracted_at"],
        "source_file": str(path),
    })


def main() -> int:
    files = sorted(RAW_DIR.glob("*/*.json"))
    if not files:
        print("No raw files found in data/raw. Run the extract step first.")
        return 1

    con = duckdb.connect(DB_PATH)
    con.execute("create schema if not exists raw")
    con.execute(CREATE_TABLE)

    for path in files:
        df = file_to_dataframe(path)
        # idempotency: remove any previous load of this same file, then insert
        con.execute("delete from raw.weather_daily where source_file = ?", [str(path)])
        con.register("df_view", df)
        con.execute("""
            insert into raw.weather_daily
            select city, weather_date, temp_max, temp_min, temp_mean,
                   precipitation_sum, wind_speed_max,
                   extract_mode, extracted_at, source_file
            from df_view
        """)
        con.unregister("df_view")
        print(f"loaded {len(df):>5} rows <- {path}")

    total = con.execute("select count(*) from raw.weather_daily").fetchone()[0]
    print(f"\nDone. raw.weather_daily now has {total} rows.")
    con.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
