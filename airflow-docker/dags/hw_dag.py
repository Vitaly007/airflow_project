import datetime as dt
import os
import sys

from airflow.models import DAG
from airflow.operators.python import PythonOperator

# path = os.path.expanduser('~/airflow_hw')
# # Добавим путь к коду проекта в переменную окружения, чтобы он был доступен python-процессу
# os.environ['PROJECT_PATH'] = path
# # Добавим путь к коду проекта в $PATH, чтобы импортировать функции
# print('trtrtrtrtr', os.environ['PROJECT_PATH'])
# sys.path.insert(0, path)
# print(sys.path.insert(0, path))

# Путь ВНУТРИ контейнера (куда мы смонтировали папку)
path = '/opt/airflow/airflow_hw'
# Добавим путь к модулям проекта в sys.path
sys.path.insert(0, os.path.join(path, 'modules'))

from pipeline import pipeline #from modules.pipeline import pipeline
# <YOUR_IMPORTS>
from airflow.operators.bash import BashOperator
from predict import predict #from modules.predict import predict
from my import my #from modules.my import my

args = {
    'owner': 'airflow',
    'start_date': dt.datetime(2026, 1, 18),
    'retries': 1,
    'retry_delay': dt.timedelta(minutes=1),
    'depends_on_past': False,
}

with DAG(
        dag_id='car_price_prediction',
        schedule_interval="00 15 * * *",
        default_args=args,
        catchup=False,  # Важно! Чтобы не запускались старые даги
        max_active_runs=1,
) as dag:
    # pipeline = PythonOperator(
    #     task_id='pipeline',
    #     python_callable=pipeline,
    # )
    # # <YOUR_CODE>

    # небольшой тест
    first = BashOperator(
        task_id='welcome',
        bash_command='echo "welcome!"'
    )
    # попробуем создать пайтон-оператор
    my_task  = PythonOperator(
        task_id='my',
        python_callable=my,
    )
    pipeline = PythonOperator(
        task_id='pipeline',
        python_callable=pipeline,
    )
    predict_task  = PythonOperator(
        task_id='predict',
        python_callable=predict,
    )
    first >> my_task >> pipeline >> predict_task

