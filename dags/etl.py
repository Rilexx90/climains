from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os
sys.path.insert(0, '/home/riliwan/climains')
from pipeline import extract, transform, load

default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "start_date": datetime(2024, 1, 1),
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id = "weather_etl_pipeline",
    default_args=default_args,
    schedule=timedelta(hours=1),
    catchup=False,
) as dag:
    
    extract_task = PythonOperator(
        task_id="extract_weather_data",
        python_callable=extract,
        do_xcom_push=True,
    )
    transform_task = PythonOperator(
        task_id="transform_weather_data",
        python_callable=transform,
        op_args=["{{ ti.xcom_pull(task_ids='extract_weather_data') }}"],
        do_xcom_push=True,
    )
    load_task = PythonOperator(
        task_id="load_weather_data",
        python_callable=load,
        op_args=["{{ ti.xcom_pull(task_ids='transform_weather_data') }}"],
    )
    extract_task >> transform_task >> load_task