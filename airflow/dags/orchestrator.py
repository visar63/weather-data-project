from airflow.sdk import dag, task
from datetime import datetime, timedelta
from airflow.providers.standard.operators.python import PythonOperator
from airflow.providers.docker.operators.docker import DockerOperator
import sys
from docker.types import Mount

sys.path.append('/opt/airflow/api-request')
from insert_records import main as insert_records_main

default_args = {
    'description': 'Orchestrator DAG for weather data project',
    'start_date': datetime(2026, 4, 26),
    'catchup': False
}

@dag(
    dag_id='weather_api_dbt_orchestrator',
    schedule=timedelta(minutes=3),
    default_args=default_args,
    tags=['orchestrator'],
)
def weather_api_orchestrator():
    task_insert_records = PythonOperator(
        task_id='task_insert_records',
        python_callable=insert_records_main,
    )

    task_transform_data = DockerOperator(
        task_id='transform_data_',
        image='ghcr.io/dbt-labs/dbt-postgres:1.9.latest',
        command='run',
        working_dir='/usr/app',
        mounts=[
            Mount(source='/home/visar-laptop/repos/weather-data-project/dbt/my_project', target='/usr/app', type='bind'),
            Mount(source='/home/visar-laptop/repos/weather-data-project/dbt/profiles.yml', target='/root/.dbt/profiles.yml', type='bind')
        ],
        network_mode='weather-data-project_my_network',
        docker_url='unix://var/run/docker.sock',
        auto_remove='success',
    )

    task_insert_records >> task_transform_data


# Instantiate the DAG to register it
dag_instance = weather_api_orchestrator()








# from airflow.sdk import dag, task
# from datetime import datetime, timedelta
# from airflow.operators.python import PythonOperator
# # from airflow.providers.standard.operators.python.PythonOperator import PythonOperator
# import sys

# sys.path.append('/opt/airflow/api-request')
# from insert_records import main as insert_records_main

# default_args = {
#     'description': 'Orchestrator DAG for weather data project',
#     'start_date': datetime(2026, 4, 26),
#     'catchup': False,
#     # 'retries': 1,
#     # 'retry_delay': timedelta(minutes=5),
# }

# @dag(
#     dag_id='weather_data_orchestrator',
#     schedule=timedelta(minutes=5),
#     default_args=default_args,
#     tags=['orchestrator'],
# )
# def weather_orchestrator():  # ← Need a function that returns the DAG
#     task_insert_records = PythonOperator(
#         task_id='task_insert_records',
#         python_callable=insert_records_main,
#     )

# weather_orchestrator()  # ← Instantiate the DAG