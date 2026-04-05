
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.dummy import DummyOperator
from datetime import datetime, timedelta

from stocks.scripts.manager import load_history_task, cleanup_old_files_task
from stocks.config import MAX_RETRIES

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
    'moex_history_loader',
    default_args=default_args,
    description='Загрузка исторических данных MOEX с 2026-01-01',
    schedule_interval=None,  # Ручной запуск
    catchup=False,
    tags=['moex', 'history'],
)

start = DummyOperator(task_id='start', dag=dag)

load_data = PythonOperator(
    task_id='load_history_data',
    python_callable=load_history_task,
    dag=dag,
)

cleanup = PythonOperator(
    task_id='cleanup_old_files',
    python_callable=cleanup_old_files_task,
    dag=dag,
)

end = DummyOperator(task_id='end', dag=dag)

start >> load_data >> cleanup >> end