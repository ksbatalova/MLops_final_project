from datetime import datetime,timedelta
import urllib.request
from airflow import DAG
from airflow.operators.python import PythonOperator
def post(path):
    req=urllib.request.Request("http://api:8000"+path,data=b"{}",headers={"Content-Type":"application/json"},method="POST")
    with urllib.request.urlopen(req,timeout=300) as r: print(r.read().decode())
with DAG("churnguard_daily_pipeline",start_date=datetime(2026,1,1),schedule="0 6 * * *",catchup=False,
 default_args={"owner":"churnguard","retries":1,"retry_delay":timedelta(minutes=2)},tags=["mlops","churn"]) as dag:
    etl=PythonOperator(task_id="batch_etl_and_predictions",python_callable=lambda:post("/internal/etl"))
    train=PythonOperator(task_id="retrain_model",python_callable=lambda:post("/admin/retrain"))
    etl >> train
