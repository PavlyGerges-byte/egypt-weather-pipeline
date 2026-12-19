# egypt-weather-pipeline

## Data Profiling

Before running dbt transformations, we profile the raw layer using `tests/profile_raw.py` to inspect row counts, nulls, temperature bounds, date coverage, and duplicate `(city, weather_date)` keys:

```bash
python tests/profile_raw.py

## dbt Transformations

The transformation layer lives in `dbt_project/egypt_weather` and runs against DuckDB:

- **Source (`raw.weather_daily`)**: Raw daily weather records ingested from Open-Meteo for Egyptian cities.
- **Staging (`models/staging/stg_weather.sql`)**: Casts columns to clean types and deduplicates records using `ROW_NUMBER()` partitioned by `(city, weather_date)`.
- **Marts (`models/marts/fct_weather_daily.sql`)**: Materialized table (8,672 rows verified) adding `temp_range` and `heat_category`.

Run `dbt run` and `dbt test` inside `dbt_project/egypt_weather`.
