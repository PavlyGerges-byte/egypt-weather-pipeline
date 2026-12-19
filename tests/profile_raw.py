"""
Data Profiling script for raw.weather_daily in DuckDB.
Checks row counts, nulls, impossible ranges, temperature bounds, date span,
and duplicate (city, weather_date) keys before dbt transformations.

Usage:
    python tests/profile_raw.py
"""
import sys
from pathlib import Path

import duckdb

DB_PATH = Path("weather.duckdb")


def main() -> int:
    if not DB_PATH.exists():
        print(f"Database not found: {DB_PATH}. Run ingestion/load_raw.py first.")
        return 1

    con = duckdb.connect(str(DB_PATH), read_only=True)

    summary_df = con.execute("""
        select
            count(*) as total_rows,
            count(distinct city) as cities_count,
            count(*) filter (where temp_max is null) as null_temp_max,
            count(*) filter (where temp_min is null) as null_temp_min,
            count(*) filter (where temp_mean is null) as null_temp_mean,
            count(*) filter (where precipitation_sum is null) as null_precip,
            count(*) filter (where wind_speed_max is null) as null_wind_max,
            count(*) filter (where temp_max < temp_min) as max_less_than_min,
            min(temp_min) as lowest_temp,
            max(temp_max) as highest_temp,
            min(weather_date) as first_day,
            max(weather_date) as last_day
        from raw.weather_daily
    """).fetchdf().T
    summary_df.columns = ["value"]

    duplicates_df = con.execute("""
        select city, weather_date, count(*) as copies
        from raw.weather_daily
        group by 1, 2
        having count(*) > 1
        order by city, weather_date
    """).fetchdf()

    con.close()

    print("=== RAW PROFILING SUMMARY (raw.weather_daily) ===")
    print(summary_df.to_string())
    print(f"\nDuplicate (city, weather_date) keys: {len(duplicates_df)}")
    if not duplicates_df.empty:
        print(duplicates_df.head(10).to_string(index=False))

    return 0


if __name__ == "__main__":
    sys.exit(main())
