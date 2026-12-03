#!/bin/bash

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

cd "$ROOT"

if [ "$#" -lt 3 ] || [ "$#" -gt 4 ]; then
    echo "Usage: $0 ENGINE QUERY VOLUME [OUTPUT]"
    echo "Engines: hive, spark, pig"
    echo "Queries: q1, q2, q3, q4"
    echo "Volumes: 100k, 500k, 1m"
    exit 1
fi

ENGINE="$1"
QUERY="$2"
VOLUME="$3"

case "$ENGINE" in
    hive|spark|pig) ;;
    *) echo "Invalid engine: $ENGINE"; exit 1 ;;
esac

case "$QUERY" in
    q1) SCRIPT="q1_projection" ;;
    q2) SCRIPT="q2_filter" ;;
    q3) SCRIPT="q3_aggregation" ;;
    q4) SCRIPT="q4_join" ;;
    *) echo "Invalid query: $QUERY"; exit 1 ;;
esac

case "$VOLUME" in
    100k|500k|1m) ;;
    *) echo "Invalid volume: $VOLUME"; exit 1 ;;
esac

OUTPUT="${4:-/project/results/validation/$QUERY/$VOLUME/$ENGINE}"

# Restrict writes to dedicated project result directories
if [[ ! "$OUTPUT" =~ ^/project/results/(validation|benchmark)/[a-zA-Z0-9_/-]+$ ]] \
    || [[ "$OUTPUT" == *".."* ]]; then
    echo "Unsafe output directory: $OUTPUT"
    exit 1
fi

echo "========================================"
echo "QUERY EXECUTION"
echo "========================================"
echo "Engine : $ENGINE"
echo "Query  : $QUERY"
echo "Volume : $VOLUME"
echo "Output : $OUTPUT"
echo "========================================"

# Never overwrite an existing result automatically
if hdfs dfs -test -e "$OUTPUT"; then
    echo "Output already exists: $OUTPUT"
    echo "Choose a new output or remove the old result manually."
    exit 1
fi

hdfs dfs -mkdir -p "$(dirname "$OUTPUT")"

case "$ENGINE" in

    hive)

        "${HIVE_HOME:?HIVE_HOME is not configured}/bin/beeline" \
            -u "jdbc:hive2:///" \
            -n "$USER" \
            --hivevar "volume=$VOLUME" \
            --hivevar "output=$OUTPUT" \
            -f "$ROOT/hive/$SCRIPT.hql"

        ;;

    spark)

        spark-submit \
            --master yarn \
            --deploy-mode client \
            "$ROOT/spark/$SCRIPT.py" \
            --volume "$VOLUME" \
            --output "hdfs://$OUTPUT"

        ;;

    pig)

        pig -x mapreduce \
            -param "volume=$VOLUME" \
            -param "output=$OUTPUT" \
            -f "$ROOT/pig/$SCRIPT.pig"

        ;;

esac

hdfs dfs -test -d "$OUTPUT"

echo
echo "QUERY EXECUTION: SUCCESS"
echo "Engine: $ENGINE"
echo "Query: $QUERY"
echo "Volume: $VOLUME"
echo "Output: $OUTPUT"
