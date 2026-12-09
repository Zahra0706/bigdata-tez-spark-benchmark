import os
import shlex

import pendulum

from datetime import timedelta
from pathlib import Path

from airflow import DAG
from airflow.operators.bash import BashOperator


ROOT = Path(__file__).resolve().parents[2]

PROJECT = shlex.quote(str(ROOT))

HADOOP = shlex.quote(
    os.environ.get(
        "HADOOP_HOME",
        str(Path.home() / "bigdata" / "hadoop")
    ) + "/bin"
)


default_args = {
    "owner": "bigdata",
    "retries": 1,
    "retry_delay": timedelta(seconds=30)
}


with DAG(
    dag_id="bigdata_healthcheck",
    description="Validate Big Data infrastructure and datasets",
    default_args=default_args,
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    max_active_tasks=1,
    tags=["bigdata", "hadoop", "validation"]
) as dag:

    check_environment = BashOperator(
        task_id="check_environment",
        bash_command=f"""
            set -euo pipefail
            export PATH={HADOOP}:$PATH

            java -version
            hadoop version
            /usr/bin/python3 --version
            jps
        """
    )

    check_hdfs = BashOperator(
        task_id="check_hdfs",
        bash_command=f"""
            set -euo pipefail
            export PATH={HADOOP}:$PATH

            hdfs dfs -ls /project/processed/movielens
            hdfs dfs -test -d /project/processed/movielens/ratings
        """
    )

    check_data_quality = BashOperator(
        task_id="check_data_quality",
        bash_command=f"""
            set -euo pipefail
            cd {PROJECT}

            /usr/bin/python3 scripts/validate_data.py
        """
    )

    check_hdfs_integrity = BashOperator(
        task_id="check_hdfs_integrity",
        bash_command=f"""
            set -euo pipefail
            export PATH={HADOOP}:$PATH
            cd {PROJECT}

            bash scripts/verify_hdfs_data.sh
        """
    )

    (
        check_environment
        >> check_hdfs
        >> check_data_quality
        >> check_hdfs_integrity
    )
