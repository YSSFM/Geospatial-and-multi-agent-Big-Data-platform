from datetime import datetime
from pathlib import Path
from airflow import DAG
from airflow.operators.python import PythonOperator


def check_input_files():
    root = Path("/opt/airflow/data/input")
    files = [p for p in root.rglob("*") if p.is_file()]
    if not files:
        raise FileNotFoundError(f"No files under {root}")
    for p in files:
        print(p.relative_to(root), p.stat().st_size, "bytes")


with DAG("role1_ingestion_check", start_date=datetime(2026, 1, 1),
         schedule=None, catchup=False):
    PythonOperator(task_id="check_input_files", python_callable=check_input_files)
