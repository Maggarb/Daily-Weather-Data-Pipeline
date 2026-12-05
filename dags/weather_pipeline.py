"""Weather pipeline DAG: fetch and load the latest observation, then rebuild the dbt models.

The two steps are existing, tested programs, so Airflow only has to schedule them,
retry them and decide the order:

    extract_and_load  ->  dbt_build
"""
import os
from datetime import datetime, timedelta

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

# The pipeline and dbt are installed in their own virtualenv inside the Airflow image,
# so their dependencies cannot clash with Airflow's own.
VENV_BIN = os.getenv("PIPELINE_VENV_BIN", "/home/airflow/venv/bin")
PROJECT_DIR = os.getenv("PIPELINE_PROJECT_DIR", "/opt/airflow/project")
DBT_DIR = os.getenv("DBT_PROJECT_DIR", "/opt/airflow/dbt")

default_args = {
    "retries": 2,                         # a failed task is tried 2 more times
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="weather_pipeline",
    description="Fetch current weather, load it into PostgreSQL, then build the dbt models",
    schedule="@hourly",
    start_date=datetime(2026, 12, 1),
    catchup=False,        # the API only returns the current weather, so past hours cannot be replayed
    max_active_runs=1,    # never run two pipelines at the same time
    default_args=default_args,
    tags=["weather", "etl", "dbt"],
) as dag:
    extract_and_load = BashOperator(
        task_id="extract_and_load",
        # Exits with code 1 on any error, which Airflow treats as a failed task (and retries).
        bash_command=f"{VENV_BIN}/python -m pipeline.run_pipeline",
        env={"PYTHONPATH": PROJECT_DIR},
        append_env=True,
    )

    dbt_build = BashOperator(
        task_id="dbt_build",
        # "dbt build" runs the models and their data tests; a failing test fails the task.
        bash_command=f"{VENV_BIN}/dbt build --project-dir {DBT_DIR} --profiles-dir {DBT_DIR}",
    )

    extract_and_load >> dbt_build
