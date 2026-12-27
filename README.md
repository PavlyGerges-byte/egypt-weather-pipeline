# 🇪🇬 Egypt Weather Daily Data Pipeline

![Pipeline Status](https://github.com/PavlyGerges-byte/egypt-weather-pipeline/actions/workflows/daily_pipeline.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.x-blue)
![DuckDB](https://img.shields.io/badge/Database-DuckDB-yellow)
![dbt](https://img.shields.io/badge/Transform-dbt-orange)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red)

An **end-to-end, automated Data Engineering pipeline** that extracts daily weather data for major Egyptian cities, profiles and cleans it using **DuckDB & dbt**, enforces a strict **Data Quality Hard Gate** before publishing, and serves live insights via a **Streamlit Dashboard**.

> **Live Dashboard:** [Egypt Weather Daily Dashboard](https://egypt-weather-pipeline-wxmd22ztbbzpjyaaa69ek6.streamlit.app)

---

## 🧠 Architecture & Orchestration Flow

Every step runs **automatically** in a strict sequence via **GitHub Actions** (`daily_pipeline.yml`). If any critical check fails, the pipeline **halts immediately** to prevent corrupted data from reaching the dashboard.

```mermaid
flowchart TD
    A[⏰ Orchestration: GitHub Actions Trigger] --> B[1. Extract: ingestion/extract_weather.py]
    B --> C[2. Load Raw: ingestion/load_raw.py]
    C --> D[3. Unified Profiling: tests/profile_raw.py]
    D --> E[4. Clean & Transform: dbt + DuckDB]
    E --> F{5. Validation Hard Gate<br/>ingestion/validate_published.py}
    F -- ❌ Failed --> G[🚨 Alert & Block Pipeline<br/>Exit Code 1]
    F -- ✅ Passed --> H[6. Publish & Serve<br/>Streamlit Cloud Dashboard]
