#!/bin/bash

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

mkdir -p logs/validation

VOLUME="${1:-500k}"

case "$VOLUME" in
    100k|500k|1m) ;;
    *) echo "Invalid volume"; exit 1 ;;
esac

QUERIES=(q1 q2 q3 q4)
ENGINES=(hive spark pig)

echo "========================================"
echo "FULL FUNCTIONAL VALIDATION"
echo "Volume: $VOLUME"
echo "========================================"

for QUERY in "${QUERIES[@]}"; do

    echo
    echo "===== QUERY: $QUERY ====="

    for ENGINE in "${ENGINES[@]}"; do

        OUTPUT="/project/results/validation/$QUERY/$VOLUME/$ENGINE"

        LOG="logs/validation/${QUERY}_${VOLUME}_${ENGINE}.log"

        if hdfs dfs -test -d "$OUTPUT"; then

            echo "Existing output: $OUTPUT"
            echo "Skipping execution; output will be validated."

        else

            bash benchmark/run_query.sh \
                "$ENGINE" "$QUERY" "$VOLUME" "$OUTPUT" \
                2>&1 | tee "$LOG"

        fi

    done

    echo
    echo "===== VALIDATING $QUERY / $VOLUME ====="

    case "$QUERY" in

        q1)

            bash benchmark/validate_q1.sh "$VOLUME" \
                2>&1 | tee "logs/validation/q1_${VOLUME}_validation.log"

            ;;

        q2)

            bash benchmark/validate_q2.sh "$VOLUME" \
                2>&1 | tee "logs/validation/q2_${VOLUME}_validation.log"

            ;;

        q3)

            python3 benchmark/validate_q3.py \
                --volume "$VOLUME" \
                2>&1 | tee "logs/validation/q3_${VOLUME}_validation.log"

            ;;

        q4)

            python3 benchmark/validate_q4.py \
                --volume "$VOLUME" \
                2>&1 | tee "logs/validation/q4_${VOLUME}_validation.log"

            ;;

    esac

    echo "VALIDATION PASSED: $QUERY / $VOLUME"

done

echo
echo "========================================"
echo "ALL QUERIES VALIDATED SUCCESSFULLY"
echo "Volume: $VOLUME"
echo "========================================"
