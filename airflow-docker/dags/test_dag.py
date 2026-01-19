import datetime as dt
from airflow.models import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator

def test_task():
    print("Test task executed!")
    with open('/tmp/test_output.txt', 'w') as f:
        f.write(f'Test at {dt.datetime.now()}')

args = {
    'owner': 'airflow',
    'start_date': dt.datetime(2024, 1, 1),
    'retries': 1,
    'retry_delay': dt.timedelta(minutes=1),
    'depends_on_past': False,
}

with DAG(
        dag_id='test_fix_dag',
        schedule_interval=None,
        default_args=args,
        catchup=False,
) as dag:
    
    bash_task = BashOperator(
        task_id='bash_test',
        bash_command='echo "Bash executed" && ls -la /opt/airflow/'
    )
    
    python_task = PythonOperator(
        task_id='python_test',
        python_callable=test_task,
    )
    
    bash_task >> python_task
