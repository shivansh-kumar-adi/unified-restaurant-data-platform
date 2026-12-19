"""Illustrative Airflow 3.0.x DAG Pattern for Medallion + WAP Orchestration."""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator

DEFAULT_ARGS = {
    "owner": "shivansh-kumar",
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
    "retry_exponential_backoff": True,
    "execution_timeout": timedelta(minutes=15),
}

with DAG(
    dag_id="sample_medallion_wap_pipeline",
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False,
    default_args=DEFAULT_ARGS,
    tags=["portfolio-example", "wap", "dbt"],
) as dag:
    build_marts_staging = BashOperator(
        task_id="dbt_build_marts_staging",
        bash_command="dbt build --target marts_staging",
    )

    promote_gold_marts = BashOperator(
        task_id="wap_atomic_promote_to_marts",
        bash_command="python -m src.warehouse.wap_promote --source marts_staging --target marts",
    )

    build_marts_staging >> promote_gold_marts
