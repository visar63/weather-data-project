from airflow.sdk import dag, task
from datetime import datetime, timedelta
from airflow.operators.python import PythonOperator
import sys

default_args = {
    'description': 'Orchestrator sample DAG for weather data project',
    'start_date': datetime(2026, 4, 26),
    'catchup': False,
}

def sample_task():
    print("This is a sample task.")

@dag(
    dag_id = 'sample_dag',
    schedule = timedelta(hours=1),
    default_args = default_args,
    tags = ['orchestrator'],
)
def sample_dag():
    task_insert_records = PythonOperator(
        task_id = 'sample_task',
        python_callable = sample_task,
    )

sample_dag()