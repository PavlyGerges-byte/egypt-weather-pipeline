from datetime import datetime
from airflow import DAG
from airflow.operators.bash import BashOperator

with DAG(
    dag_id="egypt_weather_pipeline",
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False,
) as dag:
    extract = BashOperator(
        task_id="extract",
        bash_command="python ingestion/extract_weather.py",
    )
    load_raw = BashOperator(
        task_id="load_raw",
        bash_command="python ingestion/load_raw.py",
    )
    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command="cd dbt_project/egypt_weather && dbt build",
    )

    extract >> load_raw >> dbt_build
