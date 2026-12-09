import os
import shlex

import pendulum

from datetime import timedelta
from pathlib import Path

from airflow import DAG
from airflow.operators.bash import BashOperator


ROOT = Path(__file__).resolve().parents[2]

PROJECT = shlex.quote(str(ROOT))

HADOOP_HOME = os.environ.get(
    "HADOOP_HOME",
    str(Path.home() / "bigdata" / "hadoop")
)

HIVE_HOME = os.environ.get(
    "HIVE_HOME",
    str(Path.home() / "bigdata" / "hive")
)

HADOOP_BIN = shlex.quote(
    str(Path(HADOOP_HOME) / "bin")
)

BEELINE = shlex.quote(
    str(Path(HIVE_HOME) / "bin" / "beeline")
)

PREFIX = f"""
    set -euo pipefail
    export PATH={HADOOP_BIN}:$PATH
    cd {PROJECT}
"""

default_args = {
    "owner": "bigdata",
    "retries": 1,
    "retry_delay": timedelta(seconds=30),
    "execution_timeout": timedelta(minutes=10)
}


with DAG(
    dag_id="movielens_etl",
    description="End-to-end MovieLens ETL pipeline",
    default_args=default_args,
    start_date=pendulum.datetime(
        2026, 1, 1, tz="UTC"
    ),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    max_active_tasks=1,
    tags=["bigdata", "movielens", "etl", "hdfs", "tez"]
) as dag:

    check_infrastructure = BashOperator(
        task_id="check_infrastructure",
        bash_command=PREFIX + """
            java -version
            hadoop version
            hdfs dfs -ls /
            yarn node -list
        """
    )

    extract_movielens = BashOperator(
        task_id="extract_movielens",
        bash_command=PREFIX + """
            bash airflow/scripts/extract_movielens.sh
        """
    )

    transform_movielens = BashOperator(
        task_id="transform_movielens",
        bash_command=PREFIX + """
            /usr/bin/python3 scripts/prepare_movielens.py
        """
    )

    validate_data_quality = BashOperator(
        task_id="validate_data_quality",
        bash_command=PREFIX + """
            /usr/bin/python3 scripts/validate_data.py
        """
    )

    load_hdfs = BashOperator(
        task_id="load_hdfs",
        bash_command=PREFIX + """
            bash airflow/scripts/load_hdfs.sh
        """
    )

    validate_hdfs_integrity = BashOperator(
        task_id="validate_hdfs_integrity",
        bash_command=PREFIX + """
            bash scripts/verify_hdfs_data.sh
        """
    )

    create_hive_tables = BashOperator(
        task_id="create_hive_tables",
        bash_command=PREFIX + f"""
            {BEELINE} \
                -u "jdbc:hive2:///" \
                -n "$USER" \
                -f hive/create_tables.hql
        """
    )

    validate_hive_tables = BashOperator(
        task_id="validate_hive_tables",
        bash_command=PREFIX + f"""
            {BEELINE} \
                -u "jdbc:hive2:///" \
                -n "$USER" \
                -f hive/validate_tables.hql
        """
    )

    (
        check_infrastructure
        >> extract_movielens
        >> transform_movielens
        >> validate_data_quality
        >> load_hdfs
        >> validate_hdfs_integrity
        >> create_hive_tables
        >> validate_hive_tables
    )
