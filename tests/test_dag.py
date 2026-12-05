"""DAG integrity tests. They need Airflow installed and are skipped without it.

The most common Airflow failure is a DAG file that does not even import,
so this runs in CI before anything is deployed.
"""
import os
from pathlib import Path

import pytest

os.environ.setdefault("AIRFLOW__CORE__LOAD_EXAMPLES", "false")  # only test our own DAGs
pytest.importorskip("airflow")

from airflow.dag_processing.dagbag import DagBag  # noqa: E402

DAGS_DIR = Path(__file__).resolve().parent.parent / "dags"


@pytest.fixture(scope="module")
def dagbag():
    return DagBag(dag_folder=str(DAGS_DIR))


def test_dags_import_without_errors(dagbag):
    assert dagbag.import_errors == {}


def test_weather_pipeline_dag_exists(dagbag):
    assert "weather_pipeline" in dagbag.dags


def test_tasks_and_order(dagbag):
    dag = dagbag.dags["weather_pipeline"]
    assert {t.task_id for t in dag.tasks} == {"extract_and_load", "dbt_build"}
    assert dag.get_task("extract_and_load").downstream_task_ids == {"dbt_build"}


def test_failed_tasks_are_retried(dagbag):
    dag = dagbag.dags["weather_pipeline"]
    assert all(task.retries >= 1 for task in dag.tasks)


def test_no_backfill_flood_and_no_overlapping_runs(dagbag):
    dag = dagbag.dags["weather_pipeline"]
    assert dag.catchup is False
    assert dag.max_active_runs == 1
