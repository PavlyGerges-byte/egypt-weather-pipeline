# Egypt Weather Pipeline

Automated end-to-end weather data pipeline and public analytics dashboard for major Egyptian cities (Alexandria, Aswan, Cairo, Hurghada, Luxor, Mansoura, Sharm El-Sheikh, Tanta).

## Live Dashboard
- **Streamlit Community Cloud:** https://egypt-weather-pipeline-wxmd22ztbbzpjyaaa69ek6.streamlit.app
- **Published Data Layer:** `data/published/fct_weather_daily.csv`

## Architecture
- **Ingestion:** Python extraction & raw loading (`ingestion/extract_weather.py`, `ingestion/load_raw.py`)
- **Storage & Transformation:** DuckDB + dbt (`dbt_project/egypt_weather`) producing `fct_weather_daily`
- **Orchestration & Alerting:** GitHub Actions scheduled workflow (`.github/workflows/daily_pipeline.yml`) with Telegram failure alerts
- **Visualization:** Streamlit (`dashboard/app.py`) with city filtering, KPIs, monthly trends, and hottest days table

## Why GitHub Actions Instead of Airflow?
For a lightweight daily portfolio pipeline without a persistent VM, GitHub Actions provides zero-cost scheduling, native secret management, git-tracked exports, and Telegram alerting with minimal operational overhead.

## Project Structure
- `dashboard/app.py` — Streamlit analytical dashboard
- `data/published/fct_weather_daily.csv` — Daily published fact table
- `dbt_project/egypt_weather` — dbt models, tests, and DuckDB setup
- `ingestion/` — Extraction and loading scripts
- `.github/workflows/daily_pipeline.yml` — Scheduled daily orchestration

## Data Quality Hard Gate
- **dbt Schema Tests:** `dbt_project/egypt_weather/models/schema.yml` enforces `not_null` and `accepted_values` on `stg_weather` and `fct_weather_daily`.
- **Published CSV Validator:** `ingestion/validate_published.py` validates the 9 expected columns, city allow-list, `YYYY-MM-DD` date format, `(city, weather_date)` uniqueness, temperature bounds, non-negative rain/wind, and `heat_category` before publication.
- **CI/CD Enforcement:** `.github/workflows/daily_pipeline.yml` runs `python3 ingestion/validate_published.py` as a blocking step before `Commit and push published data`.
