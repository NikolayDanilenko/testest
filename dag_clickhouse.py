
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.dummy import DummyOperator
from datetime import datetime, timedelta

from stocks.scripts.clickhouse_loader import load_to_clickhouse_task
from stocks.config import MAX_RETRIES, STOCKS_LIST

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2026, 1, 1),
    'email_on_failure': True,
    'email_on_retry': False,
    'email': ['admin@example.com'],
    'retries': MAX_RETRIES,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'moex_to_clickhouse',
    default_args=default_args,
    description='Загрузка данных MOEX в ClickHouse',
    schedule_interval='0 20 * * 1-5',
    catchup=False,
    tags=['moex', 'clickhouse'],
    max_active_runs=1,
)

start = DummyOperator(
    task_id='start',
    dag=dag
)

load_to_clickhouse = PythonOperator(
    task_id='load_to_clickhouse',
    python_callable=load_to_clickhouse_task,
    dag=dag,
)

end = DummyOperator(
    task_id='end',
    dag=dag
)

start >> load_to_clickhouse >> end