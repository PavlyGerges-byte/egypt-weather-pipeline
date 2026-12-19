from datetime import datetime, timedelta
from pathlib import Path

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT_DIR = Path(__file__).resolve().parents[1]
DBT_DIR = PROJECT_DIR / "dbt_project" / "egypt_weather"
VENV_BIN = PROJECT_DIR / ".venv" / "bin"


def on_failure(context):
    ti = context["task_instance"]
    print(f"ALERT: task {ti.task_id} failed in DAG {ti.dag_id}")


default_args = {
    "owner": "data-eng",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "on_failure_callback": on_failure,
}

with DAG(
    dag_id="egypt_weather_pipeline",
    description="Extract -> Load -> dbt (clean, test, marts)",
    default_args=default_args,
    start_date=datetime(2026, 1, 1),
    schedule="0 2 * * *",
    catchup=False,
    tags=["weather", "portfolio"],
) as dag:
    extract = BashOperator(
        task_id="extract",
        bash_command=f"cd {PROJECT_DIR} && {VENV_BIN}/python ingestion/extract_weather.py --mode daily",
    )
    load_raw = BashOperator(
        task_id="load_raw",
        bash_command=f"cd {PROJECT_DIR} && {VENV_BIN}/python ingestion/load_raw.py",
    )
    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=f"cd {DBT_DIR} && {VENV_BIN}/dbt build",
    )
    extract >> load_raw >> dbt_build
