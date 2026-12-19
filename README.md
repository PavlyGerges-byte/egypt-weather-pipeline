# egypt-weather-pipeline

## Data Profiling

Before running dbt transformations, we profile the raw layer using `tests/profile_raw.py` to inspect row counts, nulls, temperature bounds, date coverage, and duplicate `(city, weather_date)` keys:

```bash
python tests/profile_raw.py
