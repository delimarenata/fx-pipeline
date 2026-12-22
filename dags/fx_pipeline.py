from datetime import datetime, timedelta

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

with DAG(
    dag_id="fx_pipeline",
    start_date=datetime(2026, 12, 1),
    schedule="0 17 * * 1-5",  # weekdays, 17:00 UTC
    catchup=False,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=5)},
) as dag:
    load = BashOperator(
        task_id="load",
        bash_command="python /opt/airflow/project/load.py",
    )
    build_model = BashOperator(
        task_id="build_model",
        bash_command="python /opt/airflow/project/build_model.py",
    )
    check = BashOperator(
        task_id="check",
        bash_command="python /opt/airflow/project/checks.py",
    )

    load >> build_model >> check